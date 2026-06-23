# Gallery Timing Analysis

The goal was to estimate when `IHSGRAD26` would become available by comparing the prior PhotoDay galleries.

The most useful PhotoDay field was `opened_at`, which appears to represent when the gallery became publicly available. The `last_published_at` field was less useful for initial availability because older galleries had later republish dates months afterward.

## Historical timing

| Gallery | Ceremony schedule used | PhotoDay opened_at | Approximate lag |
| --- | --- | --- | --- |
| `IHSGRAD23` | June 12, 2023 at 9:00 AM ET | June 20, 2023 at 7:16 PM ET | 8 days, 10 hours |
| `IHSGRAD24` | June 18, 2024 at 9:00 AM ET | June 21, 2024 at 2:40 PM ET | 3 days, 5 hours |
| `IHSGRAD25` | June 18, 2025 at 9:00 AM ET | June 23, 2025 at 4:24 PM ET | 5 days, 7 hours |
| `IHSGRAD26` | June 17, 2026 at 9:00 AM ET | June 23, 2026 at 2:37 AM ET | 5 days, 17 hours |

## Notes

- The downloaded JPEGs did not preserve camera EXIF capture timestamps, so ceremony schedules were used as the “taken” side of the comparison.
- PhotoDay CDN URL timestamps appear to line up with image processing/upload activity shortly before opening, not camera capture time.
- The advertised 72-hour expectation was not a reliable upper bound for these galleries.

## Source schedule URLs used during the investigation

- 2025 LCPS graduation schedule PDF: `https://core-docs.s3.us-east-1.amazonaws.com/documents/asset/uploaded_file/4461/lcps/4678374/2025_Graduation_Schedule_Announced.pdf`
- 2024 LCPS graduation schedule PDF: `https://core-docs.s3.us-east-1.amazonaws.com/documents/asset/uploaded_file/4461/communications/4327160/July_28__2023_-_LCPS_Announces_2023-2024_School_Year_Graduation_Ceremony_Schedule.pdf`
- 2026 LCPS graduation schedule PDF: `https://files-backend.assets.thrillshare.com/documents/asset/uploaded_file/4461/Lcps/0429491f-1be2-4ed8-90f8-8c9ef4fe82d7/2026-graduation-schedule-rev827.pdf?disposition=inline`

