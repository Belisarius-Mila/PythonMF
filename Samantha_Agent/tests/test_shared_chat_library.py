from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor

from app.article_archive import archive_book_entry, archive_text_entry, update_article
from app.book_isbn_lookup import BookIsbnLookupError
from app.shared_chat import SharedChat, ChatError
from app.shared_chat_library import LibraryReader, PAGE_CHARS, save_reference
from tests.test_shared_chat import fixture_hub, ChatModel


def library_fixture(root):
    from app.book_taxonomy import GROUP_OPTIONS
    group = next(g for g in GROUP_OPTIONS if 'istor' in g['label'])
    book = archive_book_entry(title='Dějiny Evropy', author='Syntetická autorka',
        summary='Historie Rakouska a střední Evropy. Pouze anotace.', location='Police B',
        book_subjects_manual=[group['subject']], book_groups_manual=[group['code']], archive_root=root)['item']
    recipe = archive_text_entry(title='Jablečný koláč', text='Syntetický recept. Jablka, mouka a pečení.',
        category='recipes', archive_root=root)['item']
    place = archive_text_entry(title='Salcburk', text='Rakousko. Místo se syntetickou fotografií.',
        category='travel_places', archive_root=root)['item']
    study = archive_text_entry(title='Syntetická studie', text='Výzkum.\n' + 'Dlouhý uložený text.\n' * 3000,
        category='science', archive_root=root)['item']
    return book, recipe, place, study


class LibraryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)/'archive'
        self.book, self.recipe, self.place, self.study = library_fixture(self.root)
        self.reader = LibraryReader(self.root)

    def test_searches_whole_catalog_accent_tolerantly_by_text_author_location_and_topic(self):
        self.assertEqual([r['id'] for r in self.reader.search('Doporuč mi něco z našich knih o historii')['items']], [self.book['id']])
        self.assertEqual(self.reader.search('synteticka autorka')['items'][0]['id'], self.book['id'])
        self.assertEqual(self.reader.search('police b')['items'][0]['book_location'], 'Police B')
        found = self.reader.prepare('Co máme uloženého o Rakousku?', {})
        self.assertEqual({r['id'] for r in found['items']}, {self.book['id'], self.place['id']})
        self.assertEqual(found['catalog_count'], 4)
        all_types = self.reader.prepare('Co máme v knihovně o Rakousku?', {})
        self.assertEqual({r['id'] for r in all_types['items']}, {self.book['id'], self.place['id']})
        self.assertEqual(self.reader.search('recepty v knihovně')['count'], 1)
        self.assertEqual(self.reader.search('knihy o neexistujicimtematu')['count'], 0)

    def test_librarian_matches_catalog_by_isbn_or_title_author_and_preserves_known_sources(self):
        book = archive_book_entry(title='Jiné domácí vydání', author='Příklad Autor',
            summary='Domácí podklady o Rakousku.', isbn='8071064912', location='Syntetická police',
            archive_root=self.root)['item']
        base = {'description': '', 'year': '', 'source': 'Knihovny.cz', 'url': 'https://www.knihovny.cz/Record/example', 'isbns': []}
        public = [{**base, 'title': 'Dějiny Evropy', 'author': 'Autorka, Syntetická'},
                  {**base, 'title': 'Stejné vydání', 'author': 'Příklad Autor', 'isbns': ['9788071064916']},
                  {**base, 'title': 'Dějiny Evropy', 'author': 'Jiná osoba'},
                  {**base, 'title': 'Nová kniha', 'author': 'Jiná osoba'}]
        with patch('app.shared_chat_library.search_public_books', return_value=public) as search:
            packet = self.reader.prepare_librarian('Najdi mi knihy o Rakousku. Co máme doma?')
        search.assert_called_once_with('Rakousku')
        self.assertEqual({row['id'] for row in packet['items']}, {self.book['id'], book['id']})
        results = packet['librarian']['public_books']
        self.assertEqual([row['catalog_status'] for row in results], ['home', 'home', 'check', 'unmatched'])
        self.assertEqual(results[1]['local_id'], book['id'])
        self.assertNotIn('Police B', json.dumps(packet['model_context']))

    def test_librarian_includes_articles_and_limits_an_explicit_article_request(self):
        article = archive_text_entry(title='Článek o Rakousku', text='Syntetický článek o historii Rakouska.',
                                     category='science', archive_root=self.root)['item']
        with patch('app.shared_chat_library.search_public_books', return_value=[]) as public_books:
            both = self.reader.prepare_librarian('Najdi mi knihy a články o Rakousku.')
            just_articles = self.reader.prepare_librarian('Najdi články o Rakousku.')
        public_books.assert_called_once_with('Rakousku')
        self.assertEqual({row['id'] for row in both['items']}, {self.book['id'], article['id']})
        self.assertEqual([row['id'] for row in just_articles['items']], [article['id']])
        self.assertEqual(just_articles['model_context']['public_article_topic'], 'Rakousku')
        self.assertNotIn(self.place['id'], [row['id'] for row in both['items']])
        self.assertIn('Syntetický článek', just_articles['model_context']['home_sources'][0]['stored_excerpt'])

    def test_librarian_can_search_home_catalog_when_the_web_is_unavailable(self):
        with patch('app.shared_chat_library.search_public_books', side_effect=BookIsbnLookupError('offline')):
            packet = self.reader.prepare_librarian('Knihy o Rakousku')
        self.assertEqual(packet['librarian']['web_status'], 'unavailable')
        self.assertEqual([item['id'] for item in packet['items']], [self.book['id']])

    def test_detective_fiction_request_excludes_articles_and_detection_matches(self):
        mystery = archive_book_entry(title='Záhada na nádraží', author='Cvičný autor',
                                     summary='Napínavé krimi.', location='Police', archive_root=self.root)['item']
        archive_book_entry(title='Příručka detekce', author='Jiný autor',
                           summary='Metody detekce kovů.', location='Police', archive_root=self.root)
        archive_text_entry(title='Detekce rakoviny', text='Detekce v syntetické studii.',
                           category='science', archive_root=self.root)
        for question in ('Chci detektivnu', 'Najdi detektivku. Články mě nezajímají.', 'Doporuč mi krimi'):
            with self.subTest(question=question), patch('app.shared_chat_library.search_public_books', return_value=[]) as public:
                packet = self.reader.prepare_librarian(question)
                self.assertEqual([item['id'] for item in packet['items']], [mystery['id']])
                self.assertEqual(packet['model_context']['public_article_topic'], '')
                public.assert_called_once_with('detektivky')

    def test_generic_librarian_query_excludes_articles_and_exposes_book_card_metadata(self):
        archive_text_entry(title='Článek o Rakousku', text='Syntetická studie o Rakousku.',
                           category='science', archive_root=self.root)
        public = {'title': 'Dějiny Evropy', 'author': 'Syntetická autorka', 'description': 'Veřejná anotace',
                  'year': '', 'source': 'Knihovny.cz', 'url': 'https://www.knihovny.cz/Record/example',
                  'isbns': ['9788071064916']}
        with patch('app.shared_chat_library.search_public_books', return_value=[public]):
            packet = self.reader.prepare_librarian('Najdi mi Rakousko.')
        self.assertEqual([item['category'] for item in packet['items']], ['books'])
        row = packet['librarian']['public_books'][0]
        self.assertEqual(row['book_location'], 'Police B')
        self.assertIn('Pouze anotace', row['description'])
        self.assertIn('9788071064916', row['cover_url'])
        self.assertEqual(packet['model_context']['public_article_topic'], '')

    def test_place_state_defaults_to_unknown_and_refuses_stale_or_non_place_updates(self):
        item_id = self.place['id']
        self.assertEqual(self.reader.detail(item_id)['item']['visit_state'], 'unknown')
        self.reader.set_visit_state(item_id, 'visited', 'unknown')
        self.assertEqual(self.reader.detail(item_id)['item']['visit_state'], 'visited')
        update_article(article_id=item_id, title='Salcburk', text='Nová poznámka',
                       category='travel_places', archive_root=self.root)
        self.assertEqual(self.reader.detail(item_id)['item']['visit_state'], 'visited')
        self.assertEqual(self.reader.prepare('Doporuč mi místo v Rakousku', {})['count'], 0)
        with self.assertRaises(ValueError):
            self.reader.set_visit_state(item_id, 'tip', 'unknown')
        with self.assertRaises(ValueError):
            self.reader.set_visit_state(self.recipe['id'], 'visited', 'unknown')
        self.assertEqual(self.reader.detail(item_id)['item']['visit_state'], 'visited')

    def test_save_request_uses_one_confirmed_answer_and_refuses_ambiguous_reference(self):
        answer = {'status':'completed', 'delivery_confirmed':True,
                  'answer':'[První](https://example.test/1) [Druhý](https://example.test/2)'}
        self.assertIn('notice', save_reference('Ulož tento článek', [answer]))
        self.assertEqual(save_reference('Ulož druhý recept', [answer]),
                         {'url':'https://example.test/2', 'category':'recipes'})
        mixed = {**answer, 'answer':'[První](https://example.test/1) a https://example.test/2.'}
        self.assertIn('notice', save_reference('Ulož tento článek', [mixed]))
        self.assertEqual(save_reference('Ulož druhý recept', [mixed]),
                         {'url':'https://example.test/2', 'category':'recipes'})
        self.assertEqual(save_reference('Ulož první místo, kam chceme jet', [answer]),
                         {'url':'https://example.test/1', 'category':'travel_places', 'visit_state':'want_to_visit'})
        self.assertIn('notice', save_reference('Ulož první', [{**answer, 'delivery_confirmed':False}]))
        self.assertIsNone(save_reference('Neukládej tento recept', [answer]))
        text_answer = {'status':'completed', 'delivery_confirmed':True, 'answer':'Syntetický text receptu.'}
        self.assertEqual(save_reference('Ulož recept', [text_answer]),
                         {'text':'Syntetický text receptu.', 'title':'', 'category':'recipes'})
        self.assertIn('notice', save_reference('Ulož druhý recept', [text_answer]))
        self.assertIn('notice', save_reference('Ulož recept', [{**text_answer, 'answer':'1. První\n2. Druhý'}]))

    def test_new_items_and_text_edits_invalidate_cache_without_writing_archive(self):
        first = self.reader.search('recepty'); self.assertEqual(first['count'], 1)
        archive_text_entry(title='Hruškový koláč', text='Hrušky.', category='recipes', archive_root=self.root)
        self.assertEqual(self.reader.search('recepty')['count'], 2)
        registry = [json.loads(s) for s in (self.root/'registry.jsonl').read_text().splitlines()]
        item = next(r for r in registry if r['id'] == self.recipe['id'])
        (self.root/item['text_file']).write_text('Nový jedinečný citronový text.')
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(self.reader.search('citronovy')['count'], 1)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_full_stored_study_pages_and_digest_guard(self):
        first = self.reader.detail(self.study['id']); self.assertTrue(first['more'])
        self.assertEqual(len(first['text']), PAGE_CHARS)
        text = first['text']; page = first
        while page['more']:
            page = self.reader.detail(self.study['id'], page['next_offset'], page['sha256']); text += page['text']
        self.assertEqual(len(text), first['total_chars'])
        self.assertIn('Dlouhý uložený text.', text)
        with self.assertRaises(ValueError): self.reader.detail(self.study['id'], PAGE_CHARS)
        with self.assertRaises(ValueError): self.reader.detail(self.study['id'], PAGE_CHARS, '0'*64)
        with self.assertRaises(ValueError): self.reader.detail(self.study['id'], -1)

    def test_natural_open_uses_previous_result_ids_and_admits_ambiguity(self):
        previous = self.reader.prepare('Co máme uloženého o Rakousku?', {})
        opened = self.reader.prepare('Otevři druhý', previous)
        self.assertEqual(opened['selected_id'], previous['items'][1]['id'])
        self.assertEqual(self.reader.prepare('Otevři to', previous)['selected_id'], '')
        recipes = self.reader.prepare('Najdi recepty', {})
        self.assertEqual(self.reader.prepare('Otevři ten recept', recipes)['selected_id'], self.recipe['id'])
        science = self.reader.prepare('Otevři syntetickou studii', {})
        self.assertEqual(science['selected_id'], self.study['id'])
        source = science['model_context']['sources'][0]
        self.assertFalse(source['text_truncated']); self.assertEqual(len(source['text']), source['text_chars'])
        self.assertIsNone(self.reader.prepare('Ahoj Samanto', previous))

    def test_corrupt_registry_duplicate_ids_and_escaping_paths_are_not_empty_success(self):
        registry = self.root/'registry.jsonl'; original = registry.read_text()
        entry = json.loads(original.splitlines()[0])
        bad = [original+'\n{broken', original+'\n'+json.dumps(entry)]
        for path in ('../../outside.txt', '/tmp/outside.txt'):
            value = dict(entry, text_file=path); bad.append(json.dumps(value))
        external = self.root.parent/'outside.txt'; external.write_text('PRIVATE OUTSIDE')
        link = self.root/'escaped.txt'; link.symlink_to(external)
        bad.append(json.dumps(dict(entry, text_file='escaped.txt')))
        for raw in bad:
            registry.write_text(raw)
            with self.assertRaises((ValueError, OSError)): self.reader.search('knihy')
        self.assertEqual(external.read_text(), 'PRIVATE OUTSIDE')


class SharedLibraryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.root = Path(temp.name); self.book, self.recipe, self.place, self.study = library_fixture(self.root/'archive')
        self.tasks = []; ChatModel.instances = []; ChatModel.fail_send = False
        self.service = SharedChat(self.root/'chat', library_reader=LibraryReader(self.root/'archive'), hub_factory=fixture_hub, launcher=self.tasks.append)
        self.host = self.action('create', name='Mint', request_id='library-create-001')
        self.token = self.host['client_token']

    def action(self, action, token=None, **payload):
        return self.service.execute({'action': action, 'editor_id': 'library-editor-001',
            **({'client_token': token} if token else {}), **payload})

    def test_phone_open_is_shared_persisted_and_never_calls_model_or_mutates_draft(self):
        paired = self.action('pair', self.token)
        phone = self.action('join', name='iPhone', code=paired['pair_code'], request_id='library-join-001')
        found = self.action('library_search', self.token, query='recepty', expected_library_revision=0)
        opened = self.action('library_open', phone['client_token'], item_id=self.recipe['id'], expected_library_revision=found['library']['revision'])
        self.assertEqual(opened['library'], self.service.status(self.token, 'library-editor-001')['library'])
        self.assertEqual(opened['draft'], found['draft'])
        self.assertEqual(self.tasks, []); self.assertEqual(ChatModel.instances, [])
        with self.assertRaises(ChatError): self.action('library_open', self.token, item_id=self.book['id'], expected_library_revision=opened['library']['revision'])
        with self.assertRaises(ChatError): self.action('library_open', self.token, item_id=self.recipe['id'], expected_library_revision=0)
        reload = SharedChat(self.root/'chat', library_reader=self.service.library_reader)
        self.assertEqual(reload.status(self.token, 'library-editor-001')['library']['selected_id'], self.recipe['id'])

    def test_place_state_requires_selected_room_item_and_preserves_newer_state(self):
        found = self.action('library_search', self.token, query='Salcburk', expected_library_revision=0)
        revision = found['library']['revision']
        with self.assertRaises(ChatError):
            self.action('library_visit_state', self.token, item_id=self.place['id'], visit_state='visited',
                        expected_state='unknown', expected_library_revision=revision)
        opened = self.action('library_open', self.token, item_id=self.place['id'], expected_library_revision=revision)
        revision = opened['library']['revision']
        saved = self.action('library_visit_state', self.token, item_id=self.place['id'], visit_state='visited',
                            expected_state='unknown', expected_library_revision=revision)
        self.assertEqual(saved['library']['items'][0]['visit_state'], 'visited')
        with self.assertRaises(ChatError):
            self.action('library_visit_state', self.token, item_id=self.place['id'], visit_state='tip',
                        expected_state='unknown', expected_library_revision=revision)
        self.assertEqual(self.service.library_reader.detail(self.place['id'])['item']['visit_state'], 'visited')
        self.assertEqual(self.tasks, [])

    def test_confirmed_source_is_saved_once_and_duplicate_is_reported(self):
        url = 'https://example.test/nova-stranka'
        state = self.action('library_save_prepare', self.token, url=url, category='recipes')
        save_id = state['library_save']['id']
        page = b'<html><head><title>Testovaci recept</title></head><body><main>Suroviny a postup pro synteticky recept.</main></body></html>'
        with patch('app.article_archive.fetch_url', return_value=page) as fetch:
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda _: self.action('library_save_confirm', self.token, save_id=save_id), range(2)))
        self.assertEqual(fetch.call_count, 1)
        final = self.service.status(self.token, 'library-editor-001')['library_save']
        self.assertEqual(final['state'], 'saved')
        self.assertTrue(any(result['library_save']['state'] == 'saved' for result in results))
        item = final['item']
        self.assertEqual(item['source_url'], url)
        self.assertEqual(item['category'], 'recipes')
        self.assertIn('Suroviny', self.service.library_reader.detail(item['id'])['text'])
        duplicate = self.action('library_save_prepare', self.token, url=url, category='recipes')
        self.assertEqual(duplicate['library_save']['state'], 'duplicate')
        self.assertEqual(duplicate['library_save']['duplicates'][0]['id'], item['id'])
        self.assertEqual(self.tasks, [])

    def test_interrupted_save_recovers_only_original_operation(self):
        url = 'https://example.test/vylet'
        state = self.action('library_save_prepare', self.token, url=url, category='travel_places')
        save_id = state['library_save']['id']
        page = b'<html><head><title>Vylet</title></head><body><main>Synteticke misto pro vylet.</main></body></html>'
        original = self.service.library_reader.save_source
        def save_then_lose_reply(*args):
            original(*args)
            raise OSError('synthetic lost result')
        with patch('app.article_archive.fetch_url', return_value=page), patch.object(self.service.library_reader, 'save_source', side_effect=save_then_lose_reply):
            result = self.action('library_save_confirm', self.token, save_id=save_id)
        self.assertEqual(result['library_save']['state'], 'unknown')
        with self.assertRaises(ChatError):
            self.action('library_save_prepare', self.token, url='https://example.test/jine', category='other')
        restored = SharedChat(self.root/'chat', library_reader=LibraryReader(self.root/'archive'))
        result = restored.execute({'action':'library_save_verify','editor_id':'library-editor-001',
                                   'client_token':self.token,'save_id':save_id})
        self.assertEqual(result['library_save']['state'], 'saved')
        self.assertEqual(result['library_save']['item']['source_url'], url)
        self.assertEqual(len([item for item in restored.library_reader.search('vylet')['items'] if item['source_url'] == url]), 1)

    def test_save_request_prepares_source_without_writing_archive_or_starting_an_extra_turn(self):
        url = 'https://example.test/recept-z-webu'
        state = self.action('claim', self.token, expected_revision=0, takeover=True)
        state = self.action('draft', self.token, text='Ulož tento recept ' + url,
                            expected_revision=state['draft']['revision'])
        before = (self.root/'archive'/'registry.jsonl').read_bytes()
        self.action('send', self.token, expected_revision=state['draft']['revision'],
                    client_message_id=state['draft']['client_message_id'])
        self.tasks.pop()()
        result = self.service.status(self.token, 'library-editor-001')
        self.assertEqual(result['library_save']['state'], 'draft')
        self.assertEqual(result['library_save']['url'], url)
        self.assertEqual(result['library_save']['category'], 'recipes')
        self.assertEqual((self.root/'archive'/'registry.jsonl').read_bytes(), before)
        self.assertEqual(sum(model.sent for model in ChatModel.instances), 1)

    def test_stale_save_preparation_cannot_overwrite_other_devices_draft(self):
        first = self.action('library_save_prepare', self.token, url='https://example.test/prvni',
                            category='other', expected_save_id='')
        with self.assertRaises(ChatError):
            self.action('library_save_prepare', self.token, url='https://example.test/druhy',
                        category='other', expected_save_id='')
        current = self.service.status(self.token, 'library-editor-001')['library_save']
        self.assertEqual(current['id'], first['library_save']['id'])
        self.assertEqual(current['url'], 'https://example.test/prvni')

    def test_natural_save_does_not_replace_a_newer_manual_proposal(self):
        state = self.action('claim', self.token, expected_revision=0, takeover=True)
        state = self.action('draft', self.token, text='Ulož https://example.test/predchozi',
                            expected_revision=state['draft']['revision'])
        self.action('send', self.token, expected_revision=state['draft']['revision'],
                    client_message_id=state['draft']['client_message_id'])
        reader = self.service.library_reader
        original = reader.source_duplicates
        def race(url):
            result = original(url)
            if url.endswith('/predchozi'):
                self.action('library_save_prepare', self.token, url='https://example.test/rucni', category='other')
            return result
        with patch.object(reader, 'source_duplicates', side_effect=race):
            self.tasks.pop()()
        current = self.service.status(self.token, 'library-editor-001')['library_save']
        self.assertEqual(current['url'], 'https://example.test/rucni')
        self.assertIn('jiný návrh', ChatModel.instances[0].sent_texts[0].casefold())

    def test_text_save_preserves_text_and_explicit_visit_status_and_detects_duplicate(self):
        text = 'Syntetický popis místa.\nDruhý odstavec.'
        draft = self.action('library_save_prepare', self.token, url='', title='Výlet', text=text,
                            category='travel_places', visit_state='want_to_visit')
        saved = self.action('library_save_confirm', self.token, save_id=draft['library_save']['id'])
        item = saved['library_save']['item']
        self.assertEqual(item['visit_state'], 'want_to_visit')
        self.assertEqual(self.service.library_reader.detail(item['id'])['text'], text)
        again = self.action('library_save_prepare', self.token, url='', title='Jiný název', text=text,
                            category='travel_places', visit_state='unknown')
        self.assertEqual(again['library_save']['state'], 'duplicate')
        self.assertEqual(again['library_save']['duplicates'][0]['id'], item['id'])

    def test_selected_text_and_url_are_both_preserved_without_downloading_page(self):
        url = 'https://example.test/vybrany-clanek'
        text = 'Přesně vybraný odstavec.\nDalší řádek.'
        draft = self.action('library_save_prepare', self.token, url=url, title='Úryvek', text=text,
                            category='other')
        self.assertEqual(draft['library_save']['text'], text)
        with patch('app.article_archive.fetch_url') as fetch:
            saved = self.action('library_save_confirm', self.token, save_id=draft['library_save']['id'])
        fetch.assert_not_called()
        item = saved['library_save']['item']
        self.assertEqual(item['source_url'], url)
        self.assertEqual(self.service.library_reader.detail(item['id'])['text'], text)
        duplicate = self.action('library_save_prepare', self.token, url=url, title='', text='', category='other')
        self.assertEqual(duplicate['library_save']['state'], 'duplicate')

    def test_followup_turn_receives_confirmed_save_state(self):
        draft = self.action('library_save_prepare', self.token, url='', title='Testovací zápis',
                            text='Syntetický text.', category='other')
        self.action('library_save_confirm', self.token, save_id=draft['library_save']['id'])
        state = self.action('claim', self.token, expected_revision=0, takeover=True)
        state = self.action('draft', self.token, text='Uložil jsi to?', expected_revision=state['draft']['revision'])
        self.action('send', self.token, expected_revision=state['draft']['revision'],
                    client_message_id=state['draft']['client_message_id'])
        self.tasks.pop()()
        self.assertIn('"state": "saved"', ChatModel.instances[0].sent_texts[0])
        self.assertIn('Testovací zápis', ChatModel.instances[0].sent_texts[0])
        self.assertEqual(sum(model.sent for model in ChatModel.instances), 1)

    def test_failure_before_writing_is_known_and_failure_after_reservation_blocks_other_rooms(self):
        url = 'https://example.test/ztraceno'
        draft = self.action('library_save_prepare', self.token, url=url, category='other')
        with patch('app.article_archive.fetch_url', side_effect=OSError('offline')):
            failed = self.action('library_save_confirm', self.token, save_id=draft['library_save']['id'])
        self.assertEqual(failed['library_save']['state'], 'not_saved')
        draft = self.action('library_save_prepare', self.token, url=url, category='other')
        page = b'<html><head><title>Ukazka</title></head><body><main>Synteticky text stranky.</main></body></html>'
        with patch('app.article_archive.fetch_url', return_value=page), patch('app.article_archive.write_article_archive', side_effect=OSError('disk')) as writer:
            failed = self.action('library_save_confirm', self.token, save_id=draft['library_save']['id'])
            self.assertEqual(failed['library_save']['state'], 'unknown')
            other = self.action('create', name='Druhá místnost', request_id='other-save-room')
            second = self.action('library_save_prepare', other['client_token'], url=url, category='other')
            blocked = self.action('library_save_confirm', other['client_token'], save_id=second['library_save']['id'])
            self.assertEqual(blocked['library_save']['state'], 'unknown')
            self.assertEqual(writer.call_count, 1)

    def test_canonical_source_duplicate_is_detected_after_fetch_and_other_room_cannot_confirm(self):
        first = 'https://example.test/clanek'
        second = 'https://example.test/jiny-odkaz'
        page = (b'<html><head><title>Ukazka</title><link rel="canonical" '
                b'href="https://example.test/original"></head><body><main>Synteticky text.</main></body></html>')
        draft = self.action('library_save_prepare', self.token, url=first, category='other')
        other = self.action('create', name='Jiná místnost', request_id='other-unique-room')
        with self.assertRaises(ChatError):
            self.action('library_save_confirm', other['client_token'], save_id=draft['library_save']['id'])
        with patch('app.article_archive.fetch_url', return_value=page):
            saved = self.action('library_save_confirm', self.token, save_id=draft['library_save']['id'])
            next_draft = self.action('library_save_prepare', self.token, url=second, category='other')
            duplicate = self.action('library_save_confirm', self.token, save_id=next_draft['library_save']['id'])
        self.assertEqual(saved['library_save']['state'], 'saved')
        self.assertEqual(duplicate['library_save']['state'], 'duplicate')
        self.assertEqual(duplicate['library_save']['item']['id'], saved['library_save']['item']['id'])

    def test_url_query_identifies_distinct_articles_but_tracking_does_not(self):
        page = b'<html><head><title>Clanek</title></head><body><main>Obsah testovaci stranky.</main></body></html>'
        with patch('app.article_archive.fetch_url', return_value=page):
            first = self.action('library_save_prepare', self.token, url='https://example.test/view?id=1', category='other')
            saved = self.action('library_save_confirm', self.token, save_id=first['library_save']['id'])
            second = self.action('library_save_prepare', self.token, url='https://example.test/view?id=2', category='other')
            self.assertEqual(second['library_save']['state'], 'draft')
            saved_second = self.action('library_save_confirm', self.token, save_id=second['library_save']['id'])
        self.assertEqual(saved_second['library_save']['state'], 'saved')
        self.assertNotEqual(saved['library_save']['item']['id'], saved_second['library_save']['item']['id'])
        tracked = self.action('library_save_prepare', self.token, url='https://example.test/view?id=1&utm_source=test', category='other')
        self.assertEqual(tracked['library_save']['state'], 'duplicate')
        self.assertEqual(tracked['library_save']['duplicates'][0]['id'], saved['library_save']['item']['id'])

    def test_authenticated_room_result_scope_and_no_raw_paths_or_model_context_in_status(self):
        self.action('library_search', self.token, query='recepty', expected_library_revision=0)
        other = self.action('create', name='Other', request_id='library-other-001')
        for token, item in [(other['client_token'], self.recipe['id']), (self.token, self.study['id']), ('0'*64, self.recipe['id'])]:
            with self.assertRaises(ChatError): self.service.library_detail(token, 'library-editor-001', item)
        result = self.service.library_detail(self.token, 'library-editor-001', self.recipe['id'])
        self.assertIn('Syntetický recept.', result['text'])
        raw = json.dumps(self.service.status(self.token, 'library-editor-001'))
        self.assertNotIn('model_context', raw); self.assertNotIn('text_file', raw); self.assertNotIn(str(self.root), raw)

    def test_library_context_enriches_exactly_one_original_turn_and_keeps_user_text(self):
        state = self.action('claim', self.token, expected_revision=0, takeover=True)
        text = 'Doporuč mi knihu o historii'
        state = self.action('draft', self.token, text=text, expected_revision=state['draft']['revision'])
        args = {'expected_revision': state['draft']['revision'], 'client_message_id': state['draft']['client_message_id']}
        self.action('send', self.token, **args); self.action('send', self.token, **args)
        self.assertEqual(len(self.tasks), 1); self.tasks.pop()()
        self.assertEqual(sum(m.sent for m in ChatModel.instances), 1)
        self.assertIn('Historie Rakouska', ChatModel.instances[0].sent_texts[0])
        status = self.service.status(self.token, 'library-editor-001')
        self.assertEqual(status['messages'][0]['user_text'], text)
        self.assertEqual(status['messages'][0]['status'], 'completed')
        self.assertEqual(status['library']['items'][0]['id'], self.book['id'])




class GuidedLibrarianTests(unittest.TestCase):
    def setUp(self):
        from app import librarian
        self.guide = librarian
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'archive'
        self.book, _, _, self.article = library_fixture(self.root)
        self.reader = LibraryReader(self.root)
        self.edition = archive_book_entry(title='Jiný titul', author='J. K. Autorka',
            summary='Poznámka ' * 150, isbn='8071064912', location='Police C', archive_root=self.root)['item']

    @staticmethod
    def answer(home, public=(), **kw):
        return json.dumps({'answer': 'Moje doporučení', 'home': home, 'public': public,
                           'articles_requested': False, 'supplements': [], **kw})

    def test_scoped_model_gets_all_books_not_six_or_articles_and_handles_initials(self):
        from app.shared_chat_library import _book_topic
        for n in range(9):
            archive_book_entry(title=f'Záhada {n}', author='A. Příklad', summary='Detektivní román.',
                               location='Dole', archive_root=self.root)
        with patch('app.librarian.public_plan', side_effect=AssertionError('online')):
            snap = self.guide.prepare(self.reader, 'J. K. Autorka', {}, 'home')
        self.assertEqual(len(snap['evidence']['home']), 11)
        self.assertEqual(_book_topic('Knihy od J. K. Autorky. Které?'), 'od J. K. Autorky')
        self.assertEqual(self.reader.search('9788071064916')['items'][0]['title'], 'Jiný titul')
        self.assertEqual(self.reader.search('8071064912')['items'][0]['title'], 'Jiný titul')
        self.assertIn('Police C', json.dumps(snap['evidence']))
        self.assertNotIn('Jablečný koláč', str(snap['evidence']))
        self.assertNotIn('Syntetická studie', str(snap['evidence']))
        self.assertNotIn(str(self.root), str(snap['evidence']))
        first = self.guide.result(self.reader, snap, self.answer([9, 3, 0, 9, True, 50, -1, 1, 2]))
        self.assertEqual(first['count'], 4)
        second = self.guide.prepare(self.reader, 'Kde je ta druhá?', first, 'home')
        self.assertEqual(second['evidence']['previous'][1]['title'], first['items'][1]['title'])

    def test_scope_and_explicit_article_selection(self):
        with patch('app.librarian.public_plan') as plan:
            home = self.guide.prepare(self.reader, 'Jen doma, bez internetu.', {}, 'both')
            self.assertEqual(home['evidence']['scope'], 'home')
            plan.assert_not_called()
            plan.return_value = {'query': '', 'articles': []}
            web = self.guide.prepare(self.reader, 'Doporuč knihu.', {}, 'web')
            self.assertEqual(web['evidence']['home'], [])
            self.assertNotIn('Police C', str(plan.call_args))
        snap = self.guide.prepare(self.reader, 'Najdi články o výzkumu.', {}, 'home')
        ref = next(row['ref'] for row in snap['evidence']['home'] if 'article' in row)
        self.assertEqual(self.guide.result(self.reader, snap, self.answer([ref]))['items'], [])
        selected = self.guide.result(self.reader, snap, self.answer([ref], articles_requested=True))
        self.assertEqual(selected['items'][0]['id'], self.article['id'])
        with self.assertRaises(ValueError):
            self.guide.result(self.reader, snap, 'broken')
        with self.assertRaises(ValueError):
            self.guide.prepare(self.reader, 'Knihy', {}, 'all')

    def test_supplements_are_isolated_and_bound_to_the_actual_edition(self):
        from app import librarian_supplements as extras
        snap = self.guide.prepare(self.reader, 'Knihy', {}, 'home')
        ref = next(row['ref'] for row in snap['evidence']['home'] if row.get('isbn'))
        original = (self.root / 'registry.jsonl').read_bytes()
        data = self.answer([ref], supplements=[{'ref': ref, 'aliases': 'A. Autorka', 'series': 'Řada 2',
                            'summary': 'Poznámka AI', 'unrelated': 'nemá se uložit'}])
        card = self.guide.result(self.reader, snap, data)['items'][0]
        self.assertEqual(card['ai_extra']['series'], 'Řada 2')
        self.assertNotIn('unrelated', card['ai_extra'])
        self.assertFalse(extras.read(self.root, {**card, 'title': 'Jiné vydání'}))
        self.assertGreater(len(self.reader.detail(card['id'])['text']), 700)
        isbn = '9788071064916'
        with patch.object(extras, 'search_public_books', return_value=[
            {'isbns': ['9788025905289'], 'description': 'Cizí vydání'},
            {'isbns': ['8071064912'], 'description': 'Správné vydání', 'url': 'https://example.org'}
        ]), patch.object(extras, 'fetch_thumbnail', return_value=(b'jpeg-data', 'stored')):
            extras._enrich(self.root, card, isbn)
        saved = extras.decorate(self.root, card)
        self.assertEqual(saved['catalog_extra']['description'], 'Správné vydání')
        self.assertEqual(extras.cover(self.root, card), b'jpeg-data')
        self.assertEqual(saved['ai_extra']['aliases'], 'A. Autorka')
        self.assertEqual(original, (self.root / 'registry.jsonl').read_bytes())

    def test_authenticated_turn_uses_schema_only_once_and_reset_drops_context(self):
        from unittest.mock import Mock
        hub = Mock()
        entries = []
        hub.snapshot.side_effect = lambda: {'messages': entries}

        def send(**params):
            entry = dict(client_message_id=params['client_message_id'], user_text=params['text'],
                         status='completed', delivery_confirmed=True, answer=self.answer([1, 2]))
            entries.append(entry)
            return {'entry': entry}

        hub.send.side_effect = send
        service = SharedChat(self.root.parent/'isolated', hub_factory=lambda path: hub, ephemeral=True,
                             library_reader=self.reader, launcher=lambda cb: cb())
        editor = 'test-editor-123'
        state = service.execute(dict(action='create', request_id='request-0001', name='Test', editor_id=editor))
        token = state['client_token']

        def act(action, **kw):
            return service.execute(dict(action=action, editor_id=editor, client_token=token, **kw))

        state = act('claim', expected_revision=0, takeover=True)
        state = act('draft', expected_revision=state['draft']['revision'], text='Co máme doma?')
        request = dict(expected_revision=state['draft']['revision'], role='librarian',
                       client_message_id=state['draft']['client_message_id'])
        with self.assertRaises(ChatError):
            act('send', **request, scope='private')
        state = act('send', **request, scope='home')
        self.assertEqual(state['messages'][-1]['answer'], 'Moje doporučení')
        self.assertEqual(state['submission']['status'], 'completed')
        self.assertEqual(state['library']['count'], 2)
        self.assertNotIn('model_context', str(state))
        self.assertEqual(hub.send.call_args.kwargs['output_schema'], self.guide.ANSWER)
        act('send', **request, scope='home')
        self.assertEqual(hub.send.call_count, 1)
        fresh = act('librarian_reset', expected_revision=state['draft']['revision'], room_id=state['room_id'])
        self.assertNotEqual(fresh['room_id'], state['room_id'])
        self.assertFalse(fresh['library'])
        self.assertFalse(fresh['messages'])
        hub.close.assert_called_once()


if __name__ == '__main__': unittest.main()
