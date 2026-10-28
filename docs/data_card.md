# Data card

| Item | Detail |
|---|---|
| Dataset | Local business lead dataset (pilot) |
| Version | Pilot, first 50 businesses |
| Owner | Muhamed Iseni (131939) |
| Purpose | Train and evaluate a model that ranks local businesses by how likely they are to be a good website client |
| Sources | Public business listings viewed manually (Google Maps in a browser), OpenStreetMap, the businesses' own websites. No automated scraping |
| Collection method | Manual: each business is opened and its features are recorded by hand into the CSV |
| Regions | Tetovo and Skopje (North Macedonia); selected German towns |
| Target size | Pilot: 50 rows. Week 7: ~200 rows. Final: 250–300 rows |
| Features | See `data_schema.md` (19 feature columns) |
| Labels | `1` / `0` / `unsure`, assigned by me with the frozen rubric v1. Subjective by design; consistency is checked by relabelling a sample |
| Licence / terms | Only facts visible on public pages are recorded, not copied content. OpenStreetMap data: ODbL |
| Sensitive data | None stored. No names, addresses, phone numbers, emails, review texts or photos. Real identities are kept only in a private, uncommitted file |
| Known limits | Small sample; labels reflect one person's judgement; regional mix is uneven; some features (mobile-friendliness, outdated look) are partly subjective; listing data changes over time (`collected_on` records when) |
| Intended use | Ranking businesses for my own outreach. The system never contacts anyone |
| Not for | Judging the quality of a business; any automated or bulk messaging |
