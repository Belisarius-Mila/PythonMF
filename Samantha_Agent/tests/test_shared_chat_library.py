from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

from app.article_archive import archive_book_entry, archive_text_entry
from app.shared_chat import LibrarianChat, ChatError
from app.shared_chat_library import LibraryReader, PAGE_CHARS, _group_public_books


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

    def test_librarian_matches_catalog_by_isbn_or_title_author_and_preserves_known_sources(self):
        book = archive_book_entry(title='Jiné domácí vydání', author='Příklad Autor',
            summary='Domácí podklady o Rakousku.', isbn='8071064912', location='Syntetická police',
            archive_root=self.root)['item']
        base = {'description': '', 'year': '', 'source': 'Knihovny.cz', 'url': 'https://www.knihovny.cz/Record/example', 'isbns': []}
        public = [{**base, 'title': 'Dějiny Evropy', 'author': 'Autorka, Syntetická'},
                  {**base, 'title': 'Stejné vydání', 'author': 'Příklad Autor', 'isbns': ['9788071064916']},
                  {**base, 'title': 'Dějiny Evropy', 'author': 'Jiná osoba'},
                  {**base, 'title': 'Nová kniha', 'author': 'Jiná osoba'}]
        results = _group_public_books(public, [item for item, _ in self.reader._records()
                                                if item['category'] == 'books'], True)
        self.assertEqual([row['catalog_status'] for row in results], ['home', 'home', 'check', 'unmatched'])
        self.assertEqual(results[1]['local_id'], book['id'])
        self.assertEqual(results[0]['book_location'], 'Police B')

    def test_new_items_and_text_edits_invalidate_cache_without_writing_archive(self):
        self.assertEqual(len(self.reader._records()), 4)
        archive_text_entry(title='Hruškový koláč', text='Hrušky.', category='recipes', archive_root=self.root)
        self.assertEqual(len(self.reader._records()), 5)
        registry = [json.loads(s) for s in (self.root/'registry.jsonl').read_text().splitlines()]
        item = next(r for r in registry if r['id'] == self.recipe['id'])
        (self.root/item['text_file']).write_text('Nový jedinečný citronový text.')
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(self.reader.detail(self.recipe['id'])['text'], 'Nový jedinečný citronový text.')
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
            with self.assertRaises((ValueError, OSError)): self.reader._records()
        self.assertEqual(external.read_text(), 'PRIVATE OUTSIDE')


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
        for n in range(9):
            archive_book_entry(title=f'Záhada {n}', author='A. Příklad', summary='Detektivní román.',
                               location='Dole', archive_root=self.root)
        with patch('app.librarian.public_plan', side_effect=AssertionError('online')):
            snap = self.guide.prepare(self.reader, 'J. K. Autorka', {}, 'home')
        self.assertEqual(len(snap['evidence']['home']), 11)
        edition = next(row for row in snap['evidence']['home'] if row['title'] == 'Jiný titul')
        self.assertIn(edition['isbn'], ('8071064912', '9788071064916'))
        self.assertEqual(edition['author'], 'J. K. Autorka')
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

    def test_home_recipe_is_readable_without_public_search_or_cookbooks(self):
        with patch('app.librarian.public_plan', side_effect=AssertionError('unexpected public search')):
            snap = self.guide.prepare(self.reader, 'Máme recept na jablečný koláč?', {}, 'home')
            recipe = next(x for x in snap['evidence']['home'] if x.get('recipe'))
            self.assertIn('Jablka', recipe['excerpt'])
            result = self.guide.result(self.reader, snap, self.answer([recipe['ref']], needs_web=False))
            self.assertEqual(result['items'][0]['category'], 'recipes')
            self.assertFalse(result['librarian']['auto_web'])
            self.assertIsNone(result['recipe'])
            title = self.guide.prepare(self.reader, 'Máme jablečný koláč?', {}, 'home')
            self.assertTrue(any(x.get('recipe') for x in title['evidence']['home']))
            again = self.guide.prepare(self.reader, 'Jak se peče?', result, 'home')
            self.assertTrue(any(x.get('recipe') for x in again['evidence']['home']))

    def test_explicit_local_only_blocks_even_a_model_web_request(self):
        with patch('app.librarian.public_plan', side_effect=AssertionError('unexpected public search')):
            for scope in ('home', 'web', 'both'):
                for suffix in ('jen doma', 'bez internetu', 'nechoď na web', 'offline', 'pouze v naší knihovně'):
                    with self.subTest(scope=scope, suffix=suffix):
                        snap = self.guide.prepare(self.reader, 'Najdi recept, ' + suffix, {}, scope)
                        packet = self.guide.result(self.reader, snap, self.answer([], needs_web=True))
                        self.assertEqual(packet['librarian']['web_status'], 'disabled')
                        self.assertFalse(packet['librarian']['auto_web'])

    def test_public_recipes_and_web_sources_do_not_require_article_keyword(self):
        plan = dict(query='', articles=[
            dict(title='Zdroj', url='https://example.org/recept', summary='Suroviny'),
            dict(title='Chyba', url='javascript:void(0)', summary='Není webový odkaz')])
        private = {'items': [{'title': 'Rodinný předpis', 'category': 'recipes'}]}
        with patch('app.librarian.public_plan', return_value=plan) as search:
            for scope in ('web', 'both'):
                snap = self.guide.prepare(self.reader, 'Najdi na internetu recept.', private, scope)
                packet = self.guide.result(self.reader, snap, self.answer([], needs_web=True))
                self.assertEqual(packet['librarian']['articles'], plan['articles'][:1])
                self.assertNotIn('Rodinný předpis', str(search.call_args))
                self.assertNotIn('Police B', str(search.call_args))
                self.assertFalse(packet['librarian']['auto_web'])
            self.assertEqual(search.call_count, 2)

            snap = self.guide.prepare(self.reader, 'Knihy bez článků', {}, 'web')
            self.assertEqual(snap['evidence']['web_articles'], [])

    def test_follow_up_can_reuse_exact_draft_without_a_new_search(self):
        with patch('app.librarian.public_plan', side_effect=AssertionError('unexpected public search')):
            recipe = {'title': 'Placka', 'text': 'Mouka a voda.\n\nZdroje\nhttps://example.org/placka'}
            for original in (recipe, dict(recipe, saved_id='already-saved')):
                snap = self.guide.prepare(self.reader, 'Ulož ho.', {'recipe': original}, 'home')
                self.assertEqual(snap['evidence']['previous_recipe'], recipe)
                packet = self.guide.result(self.reader, snap, self.answer([], needs_web=False,
                    recipe={'reuse_previous': True, 'text': 'Změna', 'title': 'Změna'}))
                self.assertEqual(packet['recipe'], original)

    def test_auto_web_miss_never_saves_or_fabricates_on_failure(self):
        for result, status in ((OSError(), 'unavailable'), ({'query': '', 'articles': []}, 'empty')):
            with patch('app.librarian.public_plan', side_effect=[result]) as search:
                snap = self.guide.prepare(self.reader, 'Dohledej mi nějaký recept', {}, 'home')
                packet = self.guide.result(self.reader, snap, self.answer([], needs_web=True,
                    recipe={'title': 'Nepodložené', 'text': 'Nepodložené'}))
                self.assertIsNone(packet['recipe'])
                self.assertTrue(packet['librarian']['auto_web'])
                self.assertEqual(packet['librarian']['web_status'], status)
                self.assertEqual(search.call_count, 1)

    def test_recipe_confirmation_is_bound_to_session_turn_revision_and_cannot_replay(self):
        from concurrent.futures import ThreadPoolExecutor
        from unittest.mock import Mock
        hub = Mock()
        entries = []
        hub.snapshot.side_effect = lambda: {'messages': entries}

        def send(**params):
            entry = dict(client_message_id=params['client_message_id'], user_text=params['text'],
                         status='completed', delivery_confirmed=True, answer=self.answer([], needs_web=True))
            entries.append(entry)
            return {'entry': entry}

        hub.send.side_effect = send
        service = LibrarianChat(self.root.parent/'chat', hub_factory=lambda path: hub,
                                library_reader=self.reader, launcher=lambda cb: cb())
        def create(name):
            return service.execute(dict(action='create', request_id=name, editor_id='editor-001'))
        def call(action, **kw):
            return service.execute(dict(action=action, editor_id='editor-001', client_token=token, **kw))

        token = create('recipe-demo-01')['client_token']
        other = create('recipe-demo-02')
        state = call('claim', expected_revision=0, takeover=True)
        question = 'Máme recept na ovocnou placku?'
        def ask(state):
            state = call('draft', expected_revision=state['draft']['revision'], text=question)
            return call('send', expected_revision=state['draft']['revision'], scope='home',
                        client_message_id=state['draft']['client_message_id'], role='librarian')
        plan = dict(query='', answer='Nalezeno na webu.', recipe={'title': 'Ovocná placka', 'text': 'Těsto a ovoce.'},
                    articles=[dict(title='Zdroj', url='https://example.org/placka', summary='Shrnutí')])
        before = (self.root/'registry.jsonl').read_bytes()
        with patch('app.librarian.public_plan', return_value=plan) as search:
            state = ask(state)
            search.assert_called_once_with(question, [], fallback=True)
            self.assertIn('Nalezeno na webu.', state['messages'][-1]['answer'])
            self.assertEqual(before, (self.root/'registry.jsonl').read_bytes())
            self.assertTrue(state['library']['librarian']['auto_web'])
            def approval(state):
                return dict(room_id=state['room_id'], client_message_id=state['library']['client_message_id'],
                            expected_library_revision=state['library']['revision'], confirmed=True)
            fields = approval(state)
            for bad in ({'confirmed': 1}, {'confirmed': False}, {'text': 'Podvrh'}, {'category': 'books'},
                        {'room_id': other['room_id']}, {'expected_library_revision': True},
                        {'expected_library_revision': 999}, {'client_message_id': 'another-message'}):
                with self.assertRaises(ChatError):
                    call('save_recipe', **{**fields, **bad})
            with self.assertRaises(ChatError):
                service.execute(dict(action='save_recipe', client_token=other['client_token'],
                                     editor_id='editor-001', **fields))
            self.assertEqual(before, (self.root/'registry.jsonl').read_bytes())
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda _: call('save_recipe', **fields), range(2)))
            ids = {x['library']['recipe']['saved_id'] for x in results}
            self.assertEqual(len(ids), 1)
            saved = self.reader.detail(ids.pop())
            self.assertEqual(saved['item']['category'], 'recipes')
            self.assertEqual(saved['text'], 'Těsto a ovoce.\n\nZdroje\nhttps://example.org/placka')
            state = ask(results[0])
            with self.assertRaises(ChatError):
                call('save_recipe', **fields)
            state = call('save_recipe', **approval(state))
            self.assertTrue(state['library']['recipe']['duplicate'])
            self.assertEqual(len(self.reader._records()), 6)
            self.assertEqual(search.call_count, 2)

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
        service = LibrarianChat(self.root.parent/'isolated', hub_factory=lambda path: hub,
                             library_reader=self.reader, launcher=lambda cb: cb())
        editor = 'test-editor-123'
        state = service.execute(dict(action='create', request_id='request-0001', editor_id=editor))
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
