# -*- coding: utf-8 -*-

import logging
import os
import pathlib
from typing import Any

from docutils import nodes
from PIL import Image
from sphinx import addnodes
from sphinx.builders.dirhtml import DirectoryHTMLBuilder
from sphinx.builders.html import global_toctree_for_doc
from sphinx.util.display import status_iterator
from sphinx.util.osutil import ensuredir, relative_uri, copyfile, rmtree

from .blog import Photo, PhotoBlog
from .photos import PhotoNode


THUMBNAILS_DIR = 'thumbnails'
PHOTOS_DIR = '_photos'
DEFAULT_THUMB_SIZE = (340, 226)

TEMPLATES = {
    'photo': 'aphotoblog/photo.html',
    'post': 'aphotoblog/post.html',
}

logger = logging.getLogger(__name__)


class APhotoBlogBuilder(DirectoryHTMLBuilder):

    name = 'aphotoblogbuilder'

    def __init__(self, *args, **kwargs):
        r = super().__init__(*args, **kwargs)
        self.photodir = pathlib.Path(PHOTOS_DIR)
        self.photos = {}
        self.thumb_size = getattr(
            self.app.config,
            'aphotoblog_thumbnail_size',
            DEFAULT_THUMB_SIZE)
        return r

    def handle_page(
        self,
        pagename: str,
        addctx: dict[str, Any],
        templatename: str = 'page.html',
        outfilename: str | None = None,
        event_arg: Any = None,
    ) -> None:
        default_baseuri = self.get_target_uri(pagename)
        ctx = {}

        page_type = self._page_type(pagename)

        templatename = TEMPLATES.get(page_type, templatename)
        blog = PhotoBlog(self.app)

        if page_type == 'photo':
            item = blog.photos[pagename]
            if item.draft:
                outpath = outfilename or self.get_outfilename(pagename)
                rmtree_ignore_notfound(outpath)
                return

            ctx['is_vertical'] = self._check_is_vertical(item)

        elif page_type == 'post':
            item = blog.posts[pagename]

        else:
            item = None

        ctx['item'] = item

        def thumb(photo: Photo):
            return thumbnail(photo, default_baseuri)

        def abspathto(to_doc):  # pragma no cover
            return self.get_target_uri(to_doc.docname)

        ctx['thumbnail'] = thumb
        ctx['thumb_width'] = self.thumb_size[0]
        ctx['thumb_height'] = self.thumb_size[1]
        ctx['abspathto'] = abspathto
        ctx.update(addctx)

        return super().handle_page(
            pagename, ctx, templatename=templatename,
            outfilename=outfilename, event_arg=event_arg)

    def post_process_photos(self, docname, doctree):
        for node in doctree.findall(PhotoNode):
            uri = node['uri']
            fname = os.path.basename(uri)
            src_path = (
                self.srcdir / self.app.env.config.aphotoblog_photo_path / uri)
            uri = self.app.builder.get_relative_uri(
                docname,
                self.photodir.as_posix())
            node['uri'] = uri + fname
            self.photos[src_path] = node

    def copy_photo_files(self):
        dest_dir = self.outdir / PHOTOS_DIR
        thumbs_dir = dest_dir / THUMBNAILS_DIR
        ensuredir(dest_dir)
        ensuredir(thumbs_dir)

        def stringify(item):
            return item

        to_copy = {k: v for k, v in self.photos.items()
                   if not self._photo_node_is_draft(v)}
        for src in status_iterator(
                to_copy,
                'Copying photos and generating thumbnails...',
                'brown',
                len(to_copy),
                self.app.verbosity,
                stringify_func=stringify,
        ):

            node = self.photos[src]
            fname = os.path.basename(node['uri'])
            dest_path = dest_dir / fname
            thumb_path = thumbs_dir / fname

            try:
                copyfile(src, dest_path, force=True)
            except FileNotFoundError:
                continue
            self._gen_thumbnail(src, thumb_path)

    def remove_old_drafts(self):
        to_remove = {k: v for k, v in self.photos.items()
                     if self._photo_node_is_draft(v)}
        dest_dir = self.outdir / PHOTOS_DIR
        thumbs_dir = dest_dir / THUMBNAILS_DIR
        for _, node in to_remove.items():
            fname = os.path.basename(node['uri'])
            dest_path = dest_dir / fname
            thumb_path = thumbs_dir / fname
            rmtree_ignore_notfound(dest_path)
            rmtree_ignore_notfound(thumb_path)

    def write_doc_serialized(self, docname, doctree):
        self.post_process_photos(docname, doctree)
        r = super().write_doc_serialized(docname, doctree)
        return r

    def prepare_writing(self, docnames):
        super().prepare_writing(docnames)
        # we have to use dirhtml as name because the search js
        # checks for it in order to create the results links.
        # if the builder is not called dirhtml the links in the
        # search results will be wrong
        self.globalcontext['builder'] = 'dirhtml'

    def finish(self):
        super().finish()
        self.remove_old_drafts()
        self.copy_photo_files()

    def _page_type(self, docname):
        """Returns `photo` for photo pages, `post` for post pages
        and `page` for all the other pages.
        """

        if docname in getattr(self.env, 'aphotoblog_photos', {}):
            return 'photo'

        elif docname in getattr(self.env, 'ablog_posts', {}):
            return 'post'

        else:
            return 'page'

    def _check_is_vertical(self, photo):
        """Checks if an image of a photo is vertical (height > width)"""
        img_path = photo.img_uri
        img = Image.open(
            self.srcdir / self.env.config.aphotoblog_photo_path / img_path)
        w, h = img.size
        return h > w

    def _photo_node_is_draft(self, node):
        return 'draft' in node

    def _gen_thumbnail(self, img_path, thumb_path):
        try:
            img = Image.open(img_path)
            crop = _crop_image(img, self.thumb_size)
            crop.thumbnail(self.thumb_size)
            crop.save(thumb_path)
        except Exception as err:  # pragma no cover
            logger.warning(
                "cannot create thumbnail file '%s': %s" %
                (img_path, err)
            )

    def _get_local_toctree(self, docname, collapse=True, **kwargs):
        blog_path = self.env.config.blog_path
        photo_path = self.env.config.aphotoblog_photo_path
        toctree = aphotoblog_global_toctree_for_doc(
            blog_path, photo_path, self.env, docname,
            self, collapse=collapse, **kwargs)
        return self.render_partial(toctree)['fragment']


def thumbnail(photo: Photo, default_baseuri):
    thumb = f'{pathlib.Path(PHOTOS_DIR)}/{THUMBNAILS_DIR}/{photo.fname}'
    uri = relative_uri(default_baseuri, thumb) or default_baseuri
    return uri


def rmtree_ignore_notfound(*args, **kwargs):
    try:
        rmtree(*args, **kwargs)
    except FileNotFoundError:
        return False
    else:
        return True


def aphotoblog_global_toctree_for_doc(blog_path, photo_path, *args, **kwargs):
    r = global_toctree_for_doc(*args, **kwargs)
    if not r:
        return r
    docname = args[1]
    r = _toctree_add_current_class(blog_path, photo_path, docname, r)
    return r


def _toctree_add_current_class(blog_path, photo_path, docname, node):
    # here we check if a page is a blog post, a blog post list, a photo page
    # or a photo list page to mark the blog/photo menu as active.
    for subnode in node.children:
        recurse_nodes = (addnodes.compact_paragraph, nodes.list_item,
                         nodes.bullet_list)
        if isinstance(subnode,  recurse_nodes):
            _toctree_add_current_class(blog_path, photo_path, docname, subnode)

        elif isinstance(subnode, nodes.reference):  # pragma no branch
            refuri = subnode['refuri']
            isblog_menu = refuri.endswith(f'{blog_path}/')
            isphoto_menu = refuri.endswith(f'{photo_path}/')
            isempty_menu = refuri.endswith('../') or refuri == ""
            isblog_item = docname.startswith(blog_path)
            isphoto_item = docname.startswith(photo_path)
            isblog = (isblog_menu or isempty_menu) and isblog_item
            isphoto = (isphoto_menu or isempty_menu) and isphoto_item
            if refuri == docname or isblog or isphoto:
                if not subnode.get('anchorname'):  # pragma no branch
                    # give the whole branch a 'current' class
                    # (useful for styling it differently)
                    branchnode = subnode
                    while branchnode:
                        branchnode['classes'].append('current')
                        branchnode = branchnode.parent

                while subnode:
                    subnode['iscurrent'] = True
                    subnode = subnode.parent

    return node


def _crop_image(img, size):
    """Crops an image in the center"""
    cur_width, cur_height = img.size
    new_width, new_height = size

    ratio = max(float(new_width) / cur_width,
                float(new_height) / cur_height)
    x = (cur_width * ratio)
    y = (cur_height * ratio)
    xd = abs(new_width - x)
    yd = abs(new_height - y)
    x_diff = int(xd / 2)
    y_diff = int(yd / 2)

    box = (int(x_diff), int(y_diff), int(
        x_diff + new_width), int(y_diff + new_height))

    im = img.resize((int(x), int(y)), Image.Resampling.LANCZOS).crop(box)
    return im
