# XALPHYN

[The personal site](https://xalphyn.netlify.app/) brings together the fictional character, the artist credit and the history of SynthBeatsWaves and Programming Hub. The creator is anonymous. Character details belong to the fiction.

## Build and check

Use Python 3.10 or later. The build uses the standard library and recreates the generated directory from scratch.

```sh
python3 build.py
python3 verify_site.py
python3 -m http.server 8000 --directory dist
```

Netlify builds and verifies the same source. The production domain comes from `site.config.json` or the `XALPHYN_SITE_URL` environment variable. Netlify branch previews disable indexing. The enquiry form uses Netlify Forms under the name `xalphyn-enquiry`. A local preview shows a link to the live form. Confirm that form detection is enabled on the production project.

## Updating the archive

- Edit the permanent page titles and summaries in `pages.json`. Their bodies are in `src/pages`.
- Edit the article collection in `src/stories.txt` and `src/xverse.txt`. An entry starts with `@@ slug|Category|Title|related-slug,another-slug`. The next line is a summary. Each further line is a paragraph. Use `## Heading`, `> Quotation`, `**emphasis**`, `[text](article-slug)`, `[text](song/title-slug)` or an ordinary link. Keep published slugs stable. The November retrospective stays in its original HTML file and is included through `!archive`.
- Edit questions in `src/faq.txt`. A header such as `@ Fiction|character` sets the category and further reading for subsequent `Question|Answer` lines. Existing question text determines its public fragment identifier.
- Keep the exact three-line bio in `src/bio.txt` and a human-readable equivalent in the profile template. The canonical portrait is `src/assets/xalphyn-pfp.webp`. The favicon and app icons use this same square picture.
- The fictional character card lives in `src/pages/persona.html` and the complete character description in `src/persona.txt`. Keep fictional ages and biographical details out of public identity metadata.
- [SynthBeatsWaves](https://synthbeatswaves.netlify.app/) maintains track and version details. Link there with `[text](sbw/music/)` or reference a specific article. Netlify handles old music bookmarks.
- The fictional XVERSE index uses the `world_groups` entries in `ui.py` for both the static links and the local lookup in `src/assets/terminal.js`. Keep aliases with the correct subjects. The terminal never runs shell code. Roleplay examples have their own category separate from the character profile.
- The year-end post buttons use the two groups in `announcements`. Medium posts use `medium_articles`, with one companion article slug per entry. Preserve earlier URLs for existing bookmarks.
- The homepage loads the original portrait through `intro.js`, once per tab. Replay is available from the bottom of the home page. Reduced motion skips it.
- Edit public accounts, invitations, music directory links and verified metadata in `site.config.json`. Keep inferred social handles outside structured identity data until confirmed. Keep personal details and unpublished character notes out of source and generated files.
- Shared layout, search and article rendering live in `ui.py`. The browser handles local bookmarks, search, bio copying and sharing with `src/assets/site.js`. Fonts and brand icons retain their included license and attribution files.

The verification script checks the generated routes, fragment IDs, the bio, character card, asset paths, structured data, form wiring and search entries. It runs offline and makes no submissions.

## MEX and the XVERSE reading path

The order in ui.world_groups drives the chapter links, topic index and MEX entries. The reader shows WHOAMI, status, stack, versions and agents. Each can be opened directly with /xverse/?cmd=versions#console or the corresponding command. Use /xverse/?entry=mirox#console for a subject. All output links point to published pages. There is no shell or model backend.

Keep old routes in ui.MOVED and netlify.toml, old section IDs in ui.SECTION_ALIASES and saved keys in site.js when renaming an entry. The builder writes noindex fallback pages on static hosts. Check both the ordinary build and CONTEXT=deploy-preview.

## Reading offline

Each build creates /downloads/XVERSE.epub from the full persona and the ordered world index. The original portrait is embedded. Links between included chapters work without a connection. Other links go to the public wiki or their original destinations. The verification step checks the package inventory, reading order, XHTML, images and internal link targets. Keep the issue date and metadata in book.py current for future editions.

## Finding a passage

The builder extracts sections directly from the public prose. Each section keeps its heading, stable fragment identifier, text and destinations. Links inside the text create the “Referenced in” lists. Navigation and suggested reading do not contribute to those lists. Include at least one meaningful in-text reference to each new entry from another page.

The site downloads `/wiki.json` on demand for search. This versioned format contains public articles, page records, questions and answers, and the ordered XVERSE collections. The legacy `/assets/search.json` remains available. Canonical names are displayed in MEX. Older lookup terms are accepted by the search and terminal scripts. When changing a name, keep the introduction and its alternate in the subject’s own article and check older links.

To review a change, search the full site and check both an exact heading and a term buried in a paragraph. Try the MEX help, status, stack and clear controls at a phone width. Check a shared section address and follow the links in both directions. The verifier also checks the JSON export and the structured data against the generated HTML.

## Books, fiction and linked archives

The [current encyclopedia](https://xalphyn.netlify.app/articles/xalphyn/) is maintained in `src/overview.txt`. Keep the [original article](https://xalphyn.netlify.app/articles/original-encyclopedia/) in `src/encyclopedia.md` as an archival source. The first 36 entries of the XVERSE reading order pair each scene in `src/serial.txt` with its full article. The story and its reference material share stable links and the companion EPUB.

The [reader](https://xalphyn.netlify.app/book/) and its offline HTML, Markdown, TXT, EPUB and JSON editions come from `src/library/manuscript.json`. Print files are separate editions with their own trim sizes. Keep the two PDFs and the cover and interior kit together when updating the print edition.

The [wiki map](https://xalphyn.netlify.app/map/) uses the static page links in `src/sbw.json` plus `src/wiki-links.json`. When SBW publishes a release, build its site, then run the following in the XALPHYN repository using the path to that build.

```sh
python3 sync_label.py ../sbw/dist
python3 build.py
python3 verify_site.py
```

Visitors can use the directory without scripting. The rendered HTML carries the full book, all questions and each article. The public exports are `/wiki.json`, `/graph.json`, `/llms.txt` and `/llms-full.txt`. Keep correspondence, unpublished plans and personal identifiers outside these sources.
