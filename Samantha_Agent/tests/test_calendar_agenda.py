from copy import deepcopy
from datetime import datetime,timedelta,timezone
from pathlib import Path
import json
import tempfile
import unittest
from app.calendar_overview import CalendarOverview
from app.calendar_agenda import CalendarAgenda, WrittenKinds, event_key
from tests.test_calendar_overview import FakePilot


class CalendarAgendaTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.now=datetime(2026,11,7,12,tzinfo=timezone.utc)
        self.pilot=FakePilot(self.root/'calendar',lambda:self.now)
        self.overview=CalendarOverview(self.pilot,clock=lambda:self.now);self.callbacks=[];self.hints={}
        self.agenda=CalendarAgenda(self.overview,launcher=self.callbacks.append,written_kinds=lambda:(self.hints,False))

    def prepare(self):
        self.overview.refresh(confirmed=True)
        self.overview.save_selection({'action':'save_selection','confirmed':True,'expected_revision':0,'read_calendar_ids':['a'],'target_calendar_id':'a'})
        self.overview.refresh(confirmed=True)
        return self.agenda.snapshot()

    def events(self,rows):
        data=self.overview._load();data['events']=rows;self.pilot._write(self.overview.path,data)

    def event(self,**changes):
        return {'calendar_id':'a','title':'Schůzka','start':(self.now+timedelta(days=1)).isoformat(),
                'end':(self.now+timedelta(days=1,hours=1)).isoformat(),'all_day':False,'timezone':'Europe/Prague',
                'start_day':'2026-11-08','end_day':'2026-11-08',**changes}

    def label(self,row,kind='task_deadline',**changes):
        view=self.agenda.snapshot()
        return self.agenda.execute({'action':'set_kind','key':row['key'],'kind':kind,'expected_selection_revision':view['selection_revision'],
            'expected_labels_revision':view['labels_revision'],'confirmed':True,**changes})

    def test_status_never_initializes_storage_or_queries_native_calendar(self):
        before=list(self.pilot.calls);v=self.agenda.snapshot()
        self.assertEqual(v['selected_count'],0);self.assertFalse(self.pilot.root.exists());self.assertEqual(self.pilot.calls,before)
        self.agenda.request_refresh();self.assertEqual(self.callbacks,[])

    def test_delete_controls_require_fresh_unique_events_in_writable_calendars(self):
        self.prepare();event=self.event();self.events([event])
        self.assertTrue(self.agenda.snapshot()['meetings'][0]['can_delete'])
        self.events([event,event]);self.assertFalse(any(e['can_delete'] for e in self.agenda.snapshot()['meetings']))
        self.events([event]);value=self.overview._load();value['calendars'][0]['writable']=False;self.pilot._write(self.overview.path,value)
        self.assertFalse(self.agenda.snapshot()['meetings'][0]['can_delete'])
        value['calendars'][0]['writable']=True;value['last_error']='source_unavailable';self.pilot._write(self.overview.path,value)
        self.assertFalse(self.agenda.snapshot()['meetings'][0]['can_delete'])

    def test_background_request_returns_cache_and_reuses_one_cross_instance_claim(self):
        self.prepare();calls=len(self.pilot.calls)
        v=self.agenda.request_refresh();self.assertTrue(v['refreshing']);self.assertEqual(len(self.pilot.calls),calls)
        other=CalendarAgenda(self.overview,launcher=self.callbacks.append,written_kinds=lambda:({},False))
        self.agenda.request_refresh();other.request_refresh();self.assertEqual(len(self.callbacks),1)
        self.callbacks.pop()();self.assertTrue(self.agenda.snapshot()['fresh']);self.assertFalse(self.agenda.snapshot()['refreshing'])
        other.request_refresh();self.assertEqual(self.callbacks,[])

    def test_refresh_after_cooldown_and_changed_selection_are_allowed(self):
        self.prepare();self.agenda.request_refresh();self.callbacks.pop()()
        self.now+=timedelta(seconds=61);self.agenda.request_refresh();self.assertEqual(len(self.callbacks),1);self.callbacks.pop()()
        d=self.overview._load();d['revision']+=1;self.pilot._write(self.overview.path,d)
        self.agenda.request_refresh();self.assertEqual(len(self.callbacks),1)

    def test_verified_calendar_write_can_refresh_cache_during_cooldown_but_keeps_single_flight(self):
        self.prepare();self.agenda.request_refresh();self.callbacks.pop()()
        self.agenda.request_refresh();self.assertEqual(self.callbacks,[])
        self.agenda.request_refresh(force=True);self.assertEqual(len(self.callbacks),1)
        self.agenda.request_refresh(force=True);self.assertEqual(len(self.callbacks),1)

    def test_failed_native_read_preserves_old_items_but_marks_them_unverified(self):
        old=self.prepare()['meetings'];self.pilot.fail=True
        self.agenda.request_refresh();self.callbacks.pop()()
        v=self.agenda.snapshot();self.assertFalse(v['fresh']);self.assertEqual(v['status'],'source_unavailable')
        self.assertEqual([e['key'] for e in v['meetings']],[e['key'] for e in old]);self.assertFalse(v['meetings'][0]['can_classify'])
        self.agenda.request_refresh();self.assertEqual(self.callbacks,[])

    def test_exception_before_overview_updates_also_invalidates_fresh_banner(self):
        self.prepare()
        self.overview.refresh=lambda **kwargs:(_ for _ in ()).throw(RuntimeError())
        self.agenda.request_refresh();self.callbacks.pop()()
        self.assertFalse(self.agenda.snapshot()['fresh'])

    def test_thirty_day_window_keeps_uncompleted_finished_and_ongoing_events(self):
        self.now=datetime(2026,12,11,16,tzinfo=timezone.utc)
        self.prepare();current=self.event(start=(self.now-timedelta(hours=1)).isoformat(),end=(self.now+timedelta(hours=1)).isoformat())
        finished=self.event(title='Hotovo',start=(self.now-timedelta(hours=2)).isoformat(),end=self.now.isoformat());far=self.event(title='Později',start=(self.now+timedelta(days=30)).isoformat(),end=(self.now+timedelta(days=31)).isoformat())
        january=[self.event(title=title,start=f'2027-01-04T{hour}:00:00+00:00',end=f'2027-01-04T{hour}:01:00+00:00',
                            start_day='2027-01-04',end_day='2027-01-04') for title,hour in [('Ranní termín','09'),('Pozdější termín','12')]]
        for event in january:
            self.hints[event_key(event)]='task_deadline'
        self.events([far,finished,current,*reversed(january)])
        view=self.agenda.snapshot()
        self.assertEqual(view['end'],'2027-01-10T16:00:00+00:00')
        self.assertEqual([row['title'] for row in view['meetings']],['Hotovo','Schůzka'])
        self.assertTrue(view['meetings'][0]['overdue'])
        self.assertEqual([row['title'] for row in view['deadlines']],['Ranní termín','Pozdější termín'])

    def test_known_types_and_user_override_split_lists_without_calendar_writes(self):
        self.prepare();event=self.event();self.events([event]);self.hints[event_key(event)]='task_deadline'
        v=self.agenda.snapshot();self.assertEqual(len(v['deadlines']),1);self.assertEqual(v['deadlines'][0]['type_source'],'samantha')
        before=self.overview.path.read_bytes();calls=len(self.pilot.calls)
        v=self.label(v['deadlines'][0],'meeting');self.assertEqual(v['meetings'][0]['type_source'],'display')
        self.assertFalse(v['calendar_writes']);self.assertEqual(self.overview.path.read_bytes(),before);self.assertEqual(len(self.pilot.calls),calls)
        self.assertEqual(len(self.label(v['meetings'][0],'auto')['deadlines']),1)

    def test_unknown_one_minute_event_is_not_guessed_to_be_deadline(self):
        self.prepare();self.events([self.event(end=(self.now+timedelta(days=1,minutes=1)).isoformat())])
        v=self.agenda.snapshot();self.assertEqual(v['deadlines'],[]);self.assertEqual(v['meetings'][0]['kind'],'event')

    def test_changed_title_or_time_does_not_inherit_annotation(self):
        v=self.prepare();self.label(v['meetings'][0]);old=self.overview._load()['events'][0]
        self.events([{**old,'title':'Změněný obsah'}]);v=self.agenda.snapshot();self.assertEqual(v['deadlines'],[])

    def test_duplicate_content_is_never_automatically_or_individually_classified(self):
        self.prepare();e=self.event();self.hints[event_key(e)]='task_deadline';self.events([e,deepcopy(e)])
        v=self.agenda.snapshot();self.assertEqual(v['deadlines'],[]);self.assertFalse(v['meetings'][0]['can_classify'])
        with self.assertRaises(ValueError):self.label(v['meetings'][0])

    def test_wrong_revision_selection_key_or_consent_cannot_change_labels(self):
        v=self.prepare();row=v['meetings'][0]
        for changes in ({'confirmed':False},{'expected_labels_revision':99},{'expected_selection_revision':99},{'key':'0'*64}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):self.label(row,**changes)
        self.assertFalse(self.agenda.labels_path.exists())

    def test_stale_and_missing_selection_do_not_display_false_empty_success(self):
        self.prepare();self.now+=timedelta(minutes=16)
        self.assertFalse(self.agenda.snapshot()['fresh'])
        with self.assertRaises(ValueError):self.label(self.agenda.snapshot()['meetings'][0])
        d=self.overview._load();d.update(revision=2,read_calendar_ids=['b']);self.pilot._write(self.overview.path,d)
        self.assertEqual(self.agenda.snapshot()['meetings'],[])

    def test_annotations_survive_restart_and_do_not_affect_native_selection(self):
        view=self.prepare();self.label(view['meetings'][0])
        other=CalendarAgenda(self.overview,written_kinds=lambda:({},False))
        self.assertEqual(len(other.snapshot()['deadlines']),1);self.assertEqual(self.overview.snapshot()['read_calendar_ids'],['a'])

    def test_corrupt_type_store_warns_and_never_overwrites_it(self):
        self.prepare();self.agenda.labels_path.write_text('broken')
        v=self.agenda.snapshot();self.assertTrue(v['classification_partial']);self.assertFalse(v['meetings'][0]['can_classify'])
        with self.assertRaises(ValueError):self.label(v['meetings'][0])
        self.assertEqual(self.agenda.labels_path.read_text(),'broken')

    def test_written_receipt_hints_only_use_verified_records_and_detect_ambiguity(self):
        email=self.root/'email.json';manual=self.root/'manual';manual.mkdir()
        e=self.event();entry={'write':{'state':'verified','verified_event':e},'draft':{'fields':{'kind':'task_deadline'}}}
        email.write_text(json.dumps({'items':{'one':entry}}))
        loader=WrittenKinds(email,manual,task_root=None);hints,partial=loader();self.assertEqual(hints[event_key(e)],'task_deadline');self.assertFalse(partial)
        d=manual/'one';d.mkdir();(d/'proposal.json').write_text(json.dumps({'fields':{'kind':'meeting'}}));(d/'write.json').write_text(json.dumps(entry['write']))
        self.assertEqual(loader()[0],{})
        email.write_text('broken');self.assertTrue(loader()[1])

    def test_event_key_canonicalizes_offsets_but_changes_with_calendar_or_content(self):
        e=self.event();offset={**e,'start':'2026-11-08T13:00:00+01:00','end':'2026-11-08T14:00:00+01:00'}
        self.assertEqual(event_key(e),event_key(offset))
        self.assertNotEqual(event_key(e),event_key({**e,'calendar_id':'b'}))

    def complete(self, event, **changes):
        view=self.agenda.snapshot()
        return self.agenda.execute({'action':'set_completed','key':event_key(event),'completed':True,
            'expected_selection_revision':view['selection_revision'],'expected_labels_revision':view['labels_revision'],
            'confirmed':True,**changes})

    def test_completion_hides_both_views_persists_restart_without_calendar_changes(self):
        self.prepare();event=self.event();self.events([event]);before=self.overview.path.read_bytes();calls=list(self.pilot.calls)
        view=self.complete(event);self.assertEqual(view['meetings'],[])
        self.assertEqual(self.agenda.display_overview(self.overview.snapshot())['events'],[])
        other=CalendarAgenda(self.overview,written_kinds=lambda:({},False))
        self.assertEqual(other.snapshot()['meetings'],[])
        self.assertEqual(len(self.overview.snapshot()['events']),1) # still busy for conflict checks
        self.assertEqual(self.overview.path.read_bytes(),before);self.assertEqual(self.pilot.calls,calls)

    def test_completion_follows_only_exact_occurrence_and_is_reversible(self):
        self.prepare();e=self.event();other=self.event(start='2026-11-09T12:00:00+00:00',end='2026-11-09T13:00:00+00:00');self.events([e,other])
        self.complete(e);self.assertEqual(len(self.agenda.snapshot()['meetings']),1)
        self.complete(e,completed=False);self.assertEqual(len(self.agenda.snapshot()['meetings']),2)

    def test_completion_stale_revision_ambiguous_and_unconfirmed_stop_without_write(self):
        self.prepare();e=self.event();self.events([e])
        for changes in [{'confirmed':False},{'expected_selection_revision':-1},{'expected_labels_revision':-1}]:
            with self.assertRaises(ValueError):self.complete(e,**changes)
        self.assertFalse(self.agenda.labels_path.exists())
        self.events([e,e])
        with self.assertRaises(ValueError):self.complete(e)
        self.events([e]);self.now+=timedelta(minutes=16)
        with self.assertRaises(ValueError):self.complete(e)

    def test_edit_follows_task_kind_and_display_annotation(self):
        self.prepare();e=self.event();self.events([e]);self.hints[event_key(e)]='task_deadline'
        new={**e,'title':'Jiný název'};self.agenda.follow_edit(e,new);self.events([new])
        self.assertEqual(self.agenda.snapshot()['deadlines'][0]['title'],'Jiný název')
        self.complete(new);self.assertEqual(self.agenda.snapshot()['deadlines'],[])
        changed={**new,'title':'Změna'};self.agenda.follow_edit(new,changed);self.events([changed])
        self.assertEqual(self.agenda.snapshot()['deadlines'],[])


    def test_overdue_survives_refresh_restart_and_months_until_completed(self):
        self.prepare()
        event=self.event()
        self.events([event])
        self.now+=timedelta(days=2)
        self.pilot.extra["events"]=[]
        self.overview.refresh(confirmed=True)
        self.now+=timedelta(days=90)
        self.overview.refresh(confirmed=True)
        restarted=CalendarAgenda(CalendarOverview(self.pilot,clock=lambda:self.now),
                                 written_kinds=lambda:({},False))
        row=restarted.snapshot()["meetings"][0]
        self.assertEqual(row["key"],event_key(event))
        self.assertTrue(row["overdue"])
        self.assertTrue(row["retained"])
        self.assertTrue(row["can_complete"])
        self.assertFalse(row["can_edit"])
        self.assertFalse(row["can_delete"])
        before=self.overview.path.read_bytes()
        calls=list(self.pilot.calls)
        self.complete(event)
        self.assertEqual(restarted.snapshot()["meetings"],[])
        self.assertEqual(self.overview.path.read_bytes(),before)
        self.assertEqual(self.pilot.calls,calls)
        self.overview.refresh(confirmed=True)
        self.assertEqual(restarted.snapshot()["meetings"],[])
        self.complete(event,completed=False)
        self.assertEqual(restarted.snapshot()["meetings"][0]["key"],event_key(event))

    def test_overdue_completion_works_from_cache_during_native_read_failure(self):
        self.prepare()
        event=self.event()
        self.events([event])
        self.now+=timedelta(days=3)
        self.pilot.fail=True
        self.overview.refresh(confirmed=True)
        row=self.agenda.snapshot()["meetings"][0]
        self.assertTrue(row["overdue"])
        self.assertTrue(row["can_complete"])
        self.assertFalse(self.agenda.snapshot()["fresh"])
        calls=list(self.pilot.calls)
        self.complete(event)
        self.assertEqual(self.agenda.snapshot()["meetings"],[])
        self.assertEqual(self.pilot.calls,calls)

    def test_retained_occurrences_respect_calendar_selection_and_duplicate_safety(self):
        self.prepare()
        event=self.event()
        self.events([event,event])
        self.now+=timedelta(days=2)
        self.pilot.extra["events"]=[]
        self.overview.refresh(confirmed=True)
        rows=self.agenda.snapshot()["meetings"]
        self.assertEqual(len(rows),2)
        self.assertTrue(all(row["overdue"] and not row["can_complete"] for row in rows))
        with self.assertRaises(ValueError):
            self.complete(event)
        self.overview.save_selection({"action":"save_selection","confirmed":True,"expected_revision":1,
                                      "read_calendar_ids":["b"],"target_calendar_id":"a"})
        self.assertEqual(self.agenda.snapshot()["meetings"],[])
        self.overview.save_selection({"action":"save_selection","confirmed":True,"expected_revision":2,
                                      "read_calendar_ids":["a"],"target_calendar_id":"a"})
        self.assertEqual(len(self.agenda.snapshot()["meetings"]),2)

    def test_completed_occurrence_stays_hidden_when_it_ages_out_of_read_window(self):
        self.prepare()
        event=self.event()
        self.events([event])
        self.complete(event)
        self.now+=timedelta(days=3)
        self.pilot.extra["events"]=[]
        self.overview.refresh(confirmed=True)
        self.assertEqual(self.agenda.snapshot()["meetings"],[])
        self.assertEqual(self.overview.snapshot()["events"],[])

    def test_verified_edit_updates_retained_occurrence_without_leaving_old_copy(self):
        self.prepare()
        event=self.event()
        self.events([event])
        self.now+=timedelta(days=3)
        self.pilot.extra["events"]=[]
        self.overview.refresh(confirmed=True)
        changed={**event,"title":"Opravená událost"}
        self.agenda.follow_edit(event,changed)
        rows=self.agenda.snapshot()["meetings"]
        self.assertEqual([row["key"] for row in rows],[event_key(changed)])


    def test_verified_deletion_does_not_resurrect_as_an_overdue_reminder(self):
        self.prepare()
        event=self.event()
        self.events([event])
        self.agenda.follow_deleted(event)
        self.now+=timedelta(days=3)
        self.pilot.extra["events"]=[]
        self.overview.refresh(confirmed=True)
        self.assertEqual(self.agenda.snapshot()["meetings"],[])
        revision=self.agenda._labels()["revision"]
        self.agenda.follow_deleted(event)
        self.assertEqual(self.agenda._labels()["revision"],revision)


    def test_all_day_overdue_starts_at_exclusive_local_midnight(self):
        self.prepare()
        event=self.event(start="2026-11-06T23:00:00Z",end="2026-11-07T22:59:59Z",
                         all_day=True,start_day="2026-11-07",end_day="2026-11-08")
        self.events([event])
        self.now=datetime(2026,11,7,22,59,59,tzinfo=timezone.utc)
        self.assertFalse(self.agenda.snapshot()["meetings"][0]["overdue"])
        self.now+=timedelta(seconds=1)
        self.assertTrue(self.agenda.snapshot()["meetings"][0]["overdue"])
        self.complete(event)
        self.assertEqual(self.agenda.snapshot()["meetings"],[])
