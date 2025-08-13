# -*- coding: utf-8 -*-

from docutils import nodes
from .blog import PhotoBlog, Photo
from .builders import thumbnail


PHOTO_LIST_TEMPLATE = 'aphotoblog/photo_list.html'


def visit_photolist(self, node):
    app = self.builder.env.app
    length = node.get('length')
    blog = PhotoBlog(app)
    photos = list(blog.photos)[:length]

    default_baseuri = self.builder.get_target_uri(self.builder.current_docname)

    def pathto(to_doc):  # pragma no cover
        return self.builder.get_relative_uri(
            self.builder.current_docname, to_doc)

    def _thumb(photo: Photo):  # pragma no cover
        return thumbnail(photo, default_baseuri)

    html = self.builder.templates.render(PHOTO_LIST_TEMPLATE, {
        'photos': photos,
        'pathto': pathto,
        'thumbnail': _thumb,
    })

    self.body.append(html)
    raise nodes.SkipNode


def depart_photolist(self, node):
    pass  # pragma no cover
