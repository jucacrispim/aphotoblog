# -*- coding: utf-8 -*-

from datetime import datetime

from docutils import nodes
from docutils.parsers.rst import directives
from docutils.parsers.rst.directives.images import Image

from .blog import PhotoBlog


DT_FMT = '%Y-%m-%d'
IMAGES_DIR = '_images'
THUMBNAILS_DIR = 'thumbnails'
PHOTO_COLLECTION_TEMPLATE = 'aphotoblog/photo_collection.html'


class PhotoNode(nodes.image):
    pass


class PhotoDirective(Image):

    option_spec = Image.option_spec.copy()
    option_spec.update({
        'date': str,
    })

    def run(self):
        reference = directives.uri(self.arguments[0])
        self.options['uri'] = reference
        _, fname = reference.rsplit('/', 1)
        thumbs = '/'.join([IMAGES_DIR, THUMBNAILS_DIR, fname])
        self.options['thumbnail_uri'] = thumbs.lstrip('/')
        dt = self.options.get('date')
        if dt:
            self.options['date'] = datetime.strptime(dt, DT_FMT)
        else:
            self.options['date'] = datetime.now()

        photo_node = PhotoNode(self.block_text, **self.options)
        return [photo_node]


def process_photos(app, doctree):
    env = app.builder.env
    blog = PhotoBlog(app)
    docname = env.docname
    photo_nodes = list(doctree.findall(PhotoNode))
    for photo_node in photo_nodes:
        blog.register_photo(docname, photo_node)


def generate_photo_pages(app):

    blog = PhotoBlog(app)
    for page in blog.photo_pages:
        context = {
            'photos': page,
        }
        yield (page.docname, context, PHOTO_COLLECTION_TEMPLATE)
