# -*- coding: utf-8 -*-

import logging

from PIL import Image

from sphinx.builders.dirhtml import DirectoryHTMLBuilder

from sphinx.environment.adapters.asset import ImageAdapter
from sphinx.util.display import status_iterator
from sphinx.util.osutil import ensuredir

from .photos import THUMBNAILS_DIR


logger = logging.getLogger(__name__)


class APhotoBlogBuilder(DirectoryHTMLBuilder):

    name = 'aphotoblogbuilder'

    def gen_thumbnails(self):
        thumb_dir = self.outdir / self.imagedir / THUMBNAILS_DIR
        ensuredir(thumb_dir)
        if self.images:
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
                    (340, 226))
                try:
                    img = Image.open(orig_img_path)
                    img.thumbnail(thumb_size, Image.LANCZOS)
                    img.save(thumb_path)
                except Exception as err:  # pragma no cover
                    logger.warning(
                        "cannot create thumbnail file '%s': %s" %
                        (self.srcdir / src, err)
                    )

    def finish(self):
        super().finish()
        self.gen_thumbnails()
