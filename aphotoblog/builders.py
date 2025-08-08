# -*- coding: utf-8 -*-

import logging
from typing import Any

from PIL import Image

from sphinx.builders.dirhtml import DirectoryHTMLBuilder

from sphinx.environment.adapters.asset import ImageAdapter
from sphinx.util.display import status_iterator
from sphinx.util.osutil import ensuredir, relative_uri

from .blog import Photo, PhotoBlog


THUMBNAILS_DIR = 'thumbnails'
DEFAULT_THUMB_SIZE = (340, 226)

TEMPLATES = {
    'photo': 'aphotoblog/photo.html',
    'post': 'aphotoblog/post.html',
}

logger = logging.getLogger(__name__)


class APhotoBlogBuilder(DirectoryHTMLBuilder):

    name = 'aphotoblogbuilder'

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
            ctx['is_vertical'] = self._check_is_vertical(item)

        elif page_type == 'post':
            item = blog.posts[pagename]

        else:
            item = None

        ctx['item'] = item

        def thumbnail(photo: Photo):
            thumb = f'{self.imagedir}/{THUMBNAILS_DIR}/{photo.fname}'
            uri = relative_uri(default_baseuri, thumb) or default_baseuri
            return uri

        ctx['thumbnail'] = thumbnail
        ctx.update(addctx)

        return super().handle_page(
            pagename, ctx, templatename=templatename,
            outfilename=outfilename, event_arg=event_arg)

    def gen_thumbnails(self):
        thumb_dir = self.outdir / self.imagedir / THUMBNAILS_DIR
        if not self.images:
            return False
        ensuredir(thumb_dir)
        stringify_func = ImageAdapter(self.app.env).get_original_image_uri
        for src in status_iterator(
            self.images,
            'generating thumbnails... ',
            'brown',
            len(self.images),
            self.app.verbosity,
            stringify_func=stringify_func,
        ):
            dest = self.images[src]
            orig_img_path = self.outdir / self.imagedir / dest
            thumb_path = thumb_dir / dest

            thumb_size = getattr(
                self.app.config,
                'aphotoblog_thumbnail_size',
                DEFAULT_THUMB_SIZE)
            try:
                img = Image.open(orig_img_path)
                crop = _crop_image(img, thumb_size)
                crop.thumbnail(thumb_size)
                crop.save(thumb_path)
            except Exception as err:
                logger.warning(
                    "cannot create thumbnail file '%s': %s" %
                    (self.srcdir / src, err)
                )

        return True

    def copy_image_files(self):
        super().copy_image_files()
        self.gen_thumbnails()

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
        img = Image.open(self.srcdir / img_path)
        w, h = img.size
        return h > w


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
