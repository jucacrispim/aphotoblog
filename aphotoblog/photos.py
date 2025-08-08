# -*- coding: utf-8 -*-

from datetime import datetime

from docutils import nodes
from docutils.parsers.rst import directives
from docutils.parsers.rst.directives.images import Image

from .blog import PhotoBlog


DT_FMTS = [
    '%Y-%m-%d',
    '%Y-%m-%d %H:%M'
]
IMAGES_DIR = '_images'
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
        self.options['fname'] = fname
        dt = self.options.get('date')
        if dt:
            for fmt in DT_FMTS:
                try:
                    self.options['date'] = datetime.strptime(dt, fmt)

                except Exception:
                    continue
                break
        else:
            self.options['date'] = datetime.now()

        photo_node = PhotoNode(self.block_text, **self.options)
        return [photo_node]


def process_photos(app, doctree):
    """Saves the photos to the app env. Marks all photos docs as orphans
    to avoid warning on build."""
    env = app.builder.env
    docname = env.docname
    aphotoblog_photos = getattr(env, 'aphotoblog_photos', {})

    photo_nodes = list(doctree.findall(PhotoNode))
    for photo_node in photo_nodes:
        title = doctree.children[0].children[0].astext()
        photo_node['title'] = title
        aphotoblog_photos[docname] = photo_node
        env.metadata[docname]['orphan'] = True
    env.aphotoblog_photos = aphotoblog_photos


def register_photos(app, env):
    """Register the photos in PhotoBlog"""

    blog = PhotoBlog(app)

    for docname, photo_node in env.aphotoblog_photos.items():
        blog.register_photo(docname, photo_node)


def generate_photo_pages(app):
    """Generate the pages for the photo list"""

    blog = PhotoBlog(app)
    for page in blog.photo_pages:
        context = {
            'photos': page,
        }
        yield (page.docname, context, PHOTO_COLLECTION_TEMPLATE)
