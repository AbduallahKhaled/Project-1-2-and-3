# Companies that hire worldwide + outsourcing companies

Compiled 2026-11-08.

| File | What's inside |
|---|---|
| `worldwide_and_outsourcing_companies.xlsx` | Main workbook with 5 tabs: Summary, Remote Companies (886), Outsourcing & Platforms (113), Job Boards (18), Sources |
| `worldwide_remote_companies.csv` | The 405 companies tagged **Worldwide**, meaning they hire from any country |
| `outsourcing_and_platforms.csv` | BPO/call centres, software outsourcing, talent networks, EOR platforms, freelance marketplaces, AI-data companies, VA agencies |
| `build_list.py` | Script that rebuilds the workbook from the open-source `remoteintech/remote-jobs` list |

**Notes**
- LinkedIn, Indeed and ZipRecruiter block automated scraping with login walls and their terms of service. They were covered through public search results, and the Job Boards tab explains how to filter them for worldwide jobs.
- Hiring policies change often. Always check which countries a job accepts on the company's own careers page. Entries in the GitHub dataset have a "Last updated in source" date, and older entries need re-checking.
