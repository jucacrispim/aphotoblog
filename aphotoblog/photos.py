# -*- coding: utf-8 -*-

from datetime import datetime
import os

from docutils import nodes
from docutils.parsers.rst import directives, Directive
from docutils.parsers.rst.directives.images import Image

from .blog import PhotoBlog


DT_FMTS = [
    '%Y-%m-%d',
    '%Y-%m-%d %H:%M'
]
PHOTO_COLLECTION_TEMPLATE = 'aphotoblog/photo_collection.html'


class PhotoNode(nodes.General, nodes.Inline, nodes.Element):

    def astext(self):
        return self.get('uri', '')


class PhotoListNode(nodes.General, nodes.Element):
    pass


class PhotoDirective(Image):

    option_spec = Image.option_spec.copy()
    option_spec.update({
        'date': str,
        'draft': directives.flag,
    })

    def run(self):
        reference = directives.uri(self.arguments[0])
        self.options['uri'] = reference
        _, fname = reference.rsplit('/', 1)
        self.options['fname'] = fname
        dt = self.options.get('date')
        if dt:
            for fmt in DT_FMTS:  # pragma no branch
                try:
                    self.options['date'] = datetime.strptime(dt, fmt)

                except Exception:  # pragma no cover
                    continue
                break
        else:
            self.options['date'] = datetime.now()

        photo_node = PhotoNode(self.block_text, **self.options)
        return [photo_node]


class PhotoListDirective(Directive):

    optional_arguments = 1

    def run(self):
        try:
            length = int(self.arguments[0])
        except (IndexError, ValueError):
            length = 5

        node = PhotoListNode()
        node['length'] = length
        return [node]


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
    """Register the photos in PhotoBlog. Checks for photos docs that need to be
    rebuild due to linking changes """

    blog = PhotoBlog(app)

    for docname, photo_node in env.aphotoblog_photos.items():
        blog.register_photo(docname, photo_node)

    # check photos that need to be rebuilt to link it to a different
    # photo
    old_photos = getattr(env, 'aphotoblog_photo_collection', {})
    to_rebuild = {}
    photo_coll = {}
    for photo in blog.photos:
        old = old_photos.get(photo.docname)
        n = photo.next if not photo.next else photo.next.docname
        p = photo.prev if not photo.prev else photo.prev.docname
        if old and (old['next'] != n or old['prev'] != p):
            to_rebuild[photo.docname] = True

        photo_info = {}
        photo_info['next'] = photo.next if not photo.next \
            else photo.next.docname
        photo_info['prev'] = photo.prev if not photo.prev \
            else photo.prev.docname

        photo_coll[photo.docname] = photo_info

    env.aphotoblog_photos_to_rebuild = to_rebuild
    env.aphotoblog_photo_collection = photo_coll


def purge_photos(app, env, docname):
    """
    Remove photo and reference to it from the standard domain when its document
    is removed or changed.
    """

    if hasattr(env, "aphotoblog_photos"):  # pragma no branch
        env.aphotoblog_photos.pop(docname, None)

    filename = os.path.split(docname)[1]
    env.domains["std"].data["labels"].pop(filename, None)
    env.domains["std"].data["anonlabels"].pop(filename, None)


def generate_photo_pages(app):
    """Generate the pages for the photo list"""

    blog = PhotoBlog(app)
    for page in blog.photo_pages:
        context = {
            'photos': page,
        }
        yield (page.docname, context, PHOTO_COLLECTION_TEMPLATE)
