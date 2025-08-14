# -*- coding: utf-8 -*-

from collections import defaultdict
import os
import pathlib
from unittest.mock import Mock

HERE = os.path.dirname(__file__)
TEST_DATA_DIR = os.path.join(HERE, '..', '..', 'testdata/test-aphotoblog')


class TestEnv:

    def __init__(self):
        self.docname = 'testdoc'
        self.metadata = defaultdict(dict)
        self.config = TestConfig()
        self.app = TEST_APP
        self.resolve_references = Mock()

    def set_versioning_method(self, *args, **kwargs):
        pass


def get_env():
    return TestEnv()


class TestConfig:

    def __init__(self):
        self.blog_archive_titles = True
        self.blog_authors = {}
        self.blog_baseurl = 'http://bla.nada'
        self.blog_default_author = None
        self.blog_default_language = None
        self.blog_default_location = None
        self.blog_feed_archives = True
        self.blog_feed_fulltext = True
        self.blog_feed_length = 10
        self.blog_feed_subtitle = True
        self.blog_feed_templates = None
        self.blog_feed_titles = None
        self.blog_languages = {}
        self.blog_locations = {}
        self.blog_path = 'blog'
        self.blog_post_pattern = None
        self.blog_title = 'oi'
        self.disqus_drafts = False
        self.disqus_pages = False
        self.disqus_shortname = None
        self.fontawesome_css_file = None
        self.fontawesome_included = None
        self.fontawesome_link_cdn = None
        self.post_always_section = False
        self.post_auto_excerpt = False
        self.post_auto_image = False
        self.post_auto_orphan = True
        self.post_date_format_short = '%d %m %y'
        self.post_date_format = '%d %m %y'
        self.post_redirect_refresh = False
        self.post_show_prev_next = True
        self.skip_injecting_base_ablog_templates = True
        self.aphotoblog_page_size = 2
        self.aphotoblog_photo_page_size = 2
        self.aphotoblog_post_summary = True
        self.aphotoblog_photo_path = 'photos'
        self.parlante_url = None
        self.parlante_client_id = None
        self.language = 'pt'
        self.project = 'test'
        self.include_patterns = ""
        self.exclude_patterns = ""

    def __getitem__(self, key):
        return {}


TEST_APP = Mock(config=TestConfig(),
                srcdir=TEST_DATA_DIR,
                confdir=TEST_DATA_DIR,
                outdir='/tmp/aphotoblog-test',
                doctreedir=TEST_DATA_DIR,
                verbosity=1)

TEST_BUILDER = Mock(env=get_env(),
                    get_relative_uri=lambda a, b: f'../{a}/',
                    get_target_uri=lambda a: '/bla',
                    outdir=pathlib.Path('/some/dir'),
                    config={'blog_baseurl': 'http://bla.net'},
                    docwriter=Mock(parts={'fragment': 'bla'}))

TEST_APP.builder = TEST_BUILDER
TEST_APP.env = get_env()
