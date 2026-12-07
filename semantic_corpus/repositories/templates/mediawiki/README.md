# MediaWiki templates — `repositories` content stream

Canonical **repository-independent** output shape for download → parse → semantify.

**Spec:** [`docs/modules/repositories/content_stream_template.md`](../../../../docs/modules/repositories/content_stream_template.md)

| File | MediaWiki title (suggested) |
|------|------------------------------|
| `Template_ContentStream.wiki` | `Template:ContentStream` |
| `Template_ContentDocument.wiki` | `Template:ContentDocument` |
| `Template_ContentMetadata.wiki` | `Template:ContentMetadata` |
| `Template_ContentTextBlock.wiki` | `Template:ContentTextBlock` |
| `Template_ContentFigure.wiki` | `Template:ContentFigure` |
| `Template_ContentSupplement.wiki` | `Template:ContentSupplement` |
| `Template_ContentCode.wiki` | `Template:ContentCode` |
| `examples/` | Specimen pages (EPMC, IPCC AR6, thesis) |

Install by copying each `Template_*.wiki` body onto the corresponding `Template:` page in a project MediaWiki (or keep as source-of-truth in-repo for exporters).
