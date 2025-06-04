# -*- coding: utf-8 -*-

import pytest


@pytest.mark.sphinx("aphotoblogbuilder", testroot="aphotoblog")
def test_blog_pages(app):

    app.build()

    assert app.statuscode == 0

    paths = [
        "blog/p/3/index.html",
        'blog/tag/a-tag/p/2/index.html',
        'blog/the-redir-page/index.html',
        'photos/index.html',
        'photos/p/2/index.html',
    ]
    for p in paths:
        page_path = app.outdir / p
        assert (page_path).exists()
