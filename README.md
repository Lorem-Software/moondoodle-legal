# Moondoodle legal and support pages

Static pages for the Moondoodle iOS app, published with GitHub Pages at
https://lorem-software.github.io/moondoodle-legal/

| Page | English | Türkçe | Español | Deutsch |
| --- | --- | --- | --- | --- |
| Home | `index.html` | `tr/index.html` | `es/index.html` | `de/index.html` |
| Privacy | `privacy.html` | `tr/privacy.html` | `es/privacy.html` | `de/privacy.html` |
| Terms | `terms.html` | `tr/terms.html` | `es/terms.html` | `de/terms.html` |
| Support | `support.html` | `tr/support.html` | `es/support.html` | `de/support.html` |
| Account deletion | `account-deletion.html` | `tr/account-deletion.html` | `es/account-deletion.html` | `de/account-deletion.html` |

English is the default and lives at the root, so its URLs never change.

## Editing

The text lives in `_content/<lang>.html`, one file per language with a marker line
before each page. The generated `.html` files are committed so Pages serves them as is.

```sh
python3 _build/build.py
```

Then commit the changed content and the regenerated pages. Update `UPDATED_ISO` in
`_build/build.py` and the visible "last updated" date in each content file when the
policy changes.

No JavaScript, web fonts, analytics or third-party requests. Colours follow
`app/src/lib/theme.ts` in the app repository.

These pages are not legal advice and should be reviewed by a lawyer before a global launch.
