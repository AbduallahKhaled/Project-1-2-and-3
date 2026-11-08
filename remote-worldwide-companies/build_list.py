import os, re, sys, csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

SRC = "/home/user/remoteintech/remote-jobs/src/companies"
OUT = sys.argv[1]

REGION_LABEL = {"worldwide": "Worldwide", "americas": "Americas", "europe": "Europe",
                "americas-europe": "Americas + Europe", "asia-pacific": "Asia-Pacific",
                "other": "Other / specific countries", None: "Unknown"}

def fm(text, key):
    m = re.search(rf"^{key}:\s*(.*)$", text, re.M)
    return m.group(1).strip().strip('"') if m else None

def section(text, name):
    m = re.search(rf"^## {name}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m: return ""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", m.group(1))
    return " ".join(s.split())[:300]

rit = []
for f in sorted(x for x in os.listdir(SRC) if x.endswith(".md")):
    t = open(os.path.join(SRC, f), encoding="utf-8").read()
    techs = re.search(r"^technologies:\s*\n((?:\s+-\s.*\n)+)", t, re.M)
    rit.append({
        "Company": fm(t, "title"),
        "Hiring region": REGION_LABEL.get(fm(t, "region"), fm(t, "region")),
        "Remote policy": (fm(t, "remote_policy") or "").replace("-", " ").title(),
        "Size": (fm(t, "company_size") or "").title(),
        "Tech / focus": ", ".join(x.strip()[2:] for x in techs.group(1).splitlines()) if techs else "",
        "Region notes": section(t, "Region"),
        "Website": fm(t, "website") or "",
        "Careers page": fm(t, "careers_url") or "",
        "Last updated in source": (fm(t, "updatedAt") or fm(t, "addedAt") or ""),
    })
region_order = ["Worldwide", "Americas + Europe", "Europe", "Americas", "Asia-Pacific", "Other / specific countries", "Unknown"]
rit.sort(key=lambda r: (region_order.index(r["Hiring region"]) if r["Hiring region"] in region_order else 9, r["Company"].lower()))

# ---------- Curated lists: outsourcing, BPO, talent networks, EOR, marketplaces, AI data ----------
C = []
def add(cat, name, what, regions, url, src):
    C.append({"Category": cat, "Company": name, "What they do / roles": what,
              "Where they hire (verify)": regions, "Careers / sign-up": url, "Found via": src})

S_SRCH = "Web search 2026 (vendor lists / job boards)"
S_KNOWN = "Well-known industry player"

for n, w, r, u, s in [
    ("Teleperformance", "Customer experience, content moderation, multilingual support", "80+ countries incl. Egypt, Philippines, India, LatAm, Europe; many work-from-home roles", "https://www.teleperformance.com/en-us/careers/", S_SRCH),
    ("Concentrix", "Customer support, tech support, CX (incl. former Webhelp)", "North America, Europe, Asia-Pacific, Africa, Middle East; remote roles in many countries", "https://jobs.concentrix.com/", S_SRCH),
    ("Foundever (ex-Sitel)", "Customer care, sales, tech support", "45 countries; remote agents in N. America & Europe + local sites", "https://www.foundever.com/careers/", S_SRCH),
    ("TTEC", "Customer service, tech support; long-time remote-first @Home program", "US, Canada, Philippines, India, Mexico, Bulgaria, Greece and more", "https://careers.ttec.com/", S_SRCH),
    ("TaskUs", "CX, trust & safety, AI data services", "Philippines, India, Mexico, Colombia, Greece, US and more", "https://www.taskus.com/careers/", S_KNOWN),
    ("Telus Digital (ex-TELUS International)", "CX, content moderation, AI data / rater roles", "Global; AI rater & annotation work open in many countries", "https://www.telusdigital.com/careers", S_SRCH),
    ("Alorica", "Customer experience / call center", "Philippines, India, LatAm, US, Europe", "https://www.alorica.com/careers/", S_KNOWN),
    ("Sutherland", "BPO, CX, digital ops", "India, Philippines, Egypt, LatAm, US, Europe", "https://www.sutherlandglobal.com/careers", S_KNOWN),
    ("Startek", "Customer experience", "India, Philippines, South Africa, LatAm, US", "https://www.startek.com/careers/", S_KNOWN),
    ("Transcom", "Multilingual customer support", "Europe, LatAm, Philippines, Tunisia; many WFH roles", "https://www.transcom.com/en/careers", S_KNOWN),
    ("Majorel (now part of Teleperformance)", "Multilingual CX", "Europe, Africa (Egypt, Morocco), Asia", "https://www.teleperformance.com/en-us/careers/", S_KNOWN),
    ("WNS", "BPO, analytics, finance & accounting", "India, Philippines, South Africa, Europe, US", "https://www.wns.com/careers", S_SRCH),
    ("[24]7.ai", "Customer service / chat support", "India, Philippines, Central America", "https://www.247.ai/careers", S_SRCH),
    ("Genpact", "BPO, finance ops, analytics", "India, Philippines, Europe, LatAm, US", "https://www.genpact.com/careers", S_KNOWN),
    ("Conduent", "BPO, transaction processing, CX", "US, Philippines, India, Jamaica, Europe", "https://careers.conduent.com/", S_KNOWN),
    ("Raya CX", "Arabic/English/European-language support", "Egypt, Saudi Arabia, UAE", "https://rayacx.com/careers/", S_KNOWN),
    ("_VOIS (Vodafone Intelligent Solutions)", "Shared services, tech, customer ops", "Egypt, India, Romania, Hungary, Turkey, Albania", "https://www.vodafone.com/careers", S_KNOWN),
    ("Working Solutions", "Independent-contractor customer support (US/Canada heavy)", "US, Canada (check listings)", "https://www.workingsolutions.com/", S_SRCH),
    ("SupportNinja", "Outsourced support & back-office", "Philippines, LatAm, Africa", "https://supportninja.com/careers/", S_KNOWN),
    ("Boldr", "Impact-sourcing CX", "Philippines, Kenya, South Africa, Serbia, LatAm", "https://www.boldrimpact.com/careers", S_KNOWN),
    ("PartnerHero", "Outsourced support for startups", "Honduras, Philippines, Romania, Mexico, remote", "https://www.partnerhero.com/careers", S_KNOWN),
    ("Peak Support", "Customer support outsourcing", "Philippines, LatAm, remote", "https://www.peaksupport.io/careers", S_KNOWN),
    ("Influx", "24/7 outsourced support (remote team)", "Worldwide remote agents", "https://influx.com/careers", S_KNOWN),
    ("Hugo", "Outsourced support & data ops", "Africa (Kenya, Ghana, Rwanda), Philippines", "https://www.hugoinc.com/careers", S_KNOWN),
    ("Outsourced.ph", "Offshore staffing for international clients", "Philippines", "https://www.outsourced.ph/careers", S_SRCH),
    ("Bottomline Assist", "BPO connecting international businesses with African talent", "Africa", "https://www.outsourceaccelerator.com/", S_SRCH),
    ("Somewhere", "Remote talent placement (LatAm, Philippines, South Africa)", "LatAm, Philippines, South Africa", "https://somewhere.com/", S_SRCH),
    ("Remote Latinos", "Places Latin American remote talent with foreign companies", "Latin America", "https://remotelatinos.com/", S_SRCH),
]: add("Outsourcing / BPO / Customer support", n, w, r, u, s)

for n, w, r, u, s in [
    ("Toptal", "Freelance network for devs, designers, finance, PM; also a fully remote employer", "Worldwide", "https://www.toptal.com/talent/apply", S_SRCH),
    ("Andela", "Full-time remote engineers for global companies", "Africa, LatAm, wider global", "https://andela.com/join-andela-community", S_SRCH),
    ("Turing", "Remote engineering + AI training / coding-data work for AI labs", "Worldwide", "https://www.turing.com/jobs", S_SRCH),
    ("Crossover", "Full-time remote roles, fixed global pay, tough assessments", "Worldwide (130+ countries)", "https://www.crossover.com/jobs", S_SRCH),
    ("Arc.dev (part of Toptal)", "Remote dev jobs + freelance", "Worldwide", "https://arc.dev/", S_SRCH),
    ("Lemon.io", "Freelance devs for startups", "Mainly Europe & LatAm", "https://lemon.io/for-developers/", S_SRCH),
    ("Proxify", "Vetted devs for European clients", "Europe, LatAm, wider global", "https://proxify.io/for-developers", S_SRCH),
    ("X-Team", "Long-term remote devs for brands", "Worldwide", "https://x-team.com/join", S_KNOWN),
    ("A.Team", "Product builders network", "Worldwide (mostly US time-zone overlap)", "https://www.a.team/", S_KNOWN),
    ("Braintrust", "Talent network for tech freelancers", "Worldwide", "https://www.usebraintrust.com/", S_KNOWN),
    ("Gun.io", "Freelance devs", "Worldwide (US-heavy clients)", "https://gun.io/", S_KNOWN),
    ("Revelo", "LatAm devs for US companies", "Latin America", "https://www.revelo.com/", S_KNOWN),
    ("BairesDev", "Nearshore software outsourcing", "Latin America (remote)", "https://www.bairesdev.com/join-us/", S_KNOWN),
    ("EPAM Systems", "Software engineering services", "50+ countries incl. Eastern Europe, India, LatAm, Central Asia", "https://www.epam.com/careers", S_KNOWN),
    ("Globant", "Digital/software services", "LatAm, Europe, India, US", "https://career.globant.com/", S_KNOWN),
    ("Endava", "Software services", "Europe, LatAm, Asia", "https://careers.endava.com/", S_KNOWN),
    ("SoftServe", "Software services", "Ukraine, Poland, Bulgaria, LatAm and more", "https://career.softserveinc.com/", S_KNOWN),
    ("N-iX", "Software outsourcing", "Ukraine, Poland, Romania, Bulgaria, Colombia, remote", "https://careers.n-ix.com/", S_KNOWN),
    ("DataArt", "Software outsourcing", "Europe, LatAm, remote", "https://www.dataart.com/career", S_KNOWN),
    ("Ciklum", "Software outsourcing", "Europe, India, remote", "https://jobs.ciklum.com/", S_KNOWN),
    ("Luxoft (DXC)", "Software outsourcing", "Europe, Asia, LatAm", "https://career.luxoft.com/", S_KNOWN),
    ("Scalable Path", "Remote dev agency", "Americas, Europe", "https://www.scalablepath.com/", S_KNOWN),
    ("Accenture", "Consulting & outsourcing (500k+ staff)", "Global offices; some remote roles", "https://www.accenture.com/careers", S_SRCH),
    ("Infosys / TCS / Wipro / HCLTech / Cognizant", "IT services & outsourcing", "India-centred, global delivery centres (incl. Egypt for some)", "https://www.infosys.com/careers/", S_KNOWN),
]: add("Talent networks / Software outsourcing", n, w, r, u, s)

for n, w, r, u, s in [
    ("Deel", "Employer-of-record & global payroll; itself fully remote (100+ countries)", "Worldwide", "https://jobs.ashbyhq.com/deel", S_SRCH),
    ("Remote.com", "EOR platform; 100% distributed team", "Worldwide", "https://remote.com/careers", S_SRCH),
    ("Oyster HR", "EOR platform; fully remote team", "Worldwide", "https://www.oysterhr.com/careers", S_KNOWN),
    ("Multiplier", "EOR / global payroll", "Asia, Europe, wider global", "https://www.usemultiplier.com/careers", S_KNOWN),
    ("Papaya Global", "Global payroll / EOR", "Global", "https://www.papayaglobal.com/careers/", S_KNOWN),
    ("Globalization Partners (G-P)", "EOR", "Global remote", "https://www.globalization-partners.com/careers/", S_KNOWN),
    ("Velocity Global", "EOR", "Global remote", "https://velocityglobal.com/careers/", S_KNOWN),
    ("Rippling", "HR/payroll incl. global EOR", "US, India, Europe and more", "https://www.rippling.com/careers", S_KNOWN),
    ("Atlas HXM", "EOR", "Global remote", "https://www.atlashxm.com/careers", S_KNOWN),
    ("Safeguard Global", "EOR / payroll", "Global", "https://www.safeguardglobal.com/careers", S_KNOWN),
]: add("EOR / global hiring platforms (they employ worldwide + let any company hire you)", n, w, r, u, s)

for n, w, r, u, s in [
    ("Upwork", "Freelance marketplace (all skills)", "Worldwide", "https://www.upwork.com/", S_KNOWN),
    ("Fiverr", "Freelance gig marketplace", "Worldwide", "https://www.fiverr.com/", S_KNOWN),
    ("Freelancer.com", "Freelance marketplace", "Worldwide", "https://www.freelancer.com/", S_KNOWN),
    ("PeoplePerHour", "Freelance marketplace (UK/EU clients)", "Worldwide", "https://www.peopleperhour.com/", S_KNOWN),
    ("Guru", "Freelance marketplace", "Worldwide", "https://www.guru.com/", S_KNOWN),
    ("Contra", "Commission-free freelance platform", "Worldwide", "https://contra.com/", S_KNOWN),
    ("Workana", "Freelance marketplace (LatAm)", "Latin America", "https://www.workana.com/", S_KNOWN),
    ("Malt", "Freelance marketplace (Europe)", "Europe", "https://www.malt.com/", S_KNOWN),
    ("Mostaql / Khamsat", "Arabic freelance marketplaces", "MENA (Arabic speakers)", "https://mostaql.com/", S_KNOWN),
]: add("Freelance marketplaces", n, w, r, u, s)

for n, w, r, u, s in [
    ("Outlier (Scale AI)", "AI training, writing & coding evaluation (absorbed Remotasks)", "Many countries; eligibility varies by project", "https://outlier.ai/", S_SRCH),
    ("DataAnnotation.tech", "AI chatbot training, coding & writing tasks", "Selected countries (US/UK/CA/AU/NZ etc. – check)", "https://www.dataannotation.tech/", S_SRCH),
    ("Mercor", "Expert contract work for AI labs (coding, domain experts)", "Worldwide", "https://work.mercor.com/", S_SRCH),
    ("Surge AI", "AI data labeling / RLHF", "Varies by project", "https://www.surgehq.ai/", S_SRCH),
    ("Appen", "Search/ads rating, transcription, data collection", "170+ countries", "https://connect.appen.com/", S_SRCH),
    ("Micro1", "AI data & engineering contractors", "Many regions", "https://www.micro1.ai/", S_SRCH),
    ("Invisible Technologies", "AI training ops; FlexJobs top work-from-anywhere employer", "Worldwide", "https://www.invisible.co/careers", S_SRCH),
    ("Alignerr (Labelbox)", "AI training experts", "Many countries", "https://www.alignerr.com/", S_KNOWN),
    ("OneForma (Centific)", "Linguistic & data annotation tasks", "Worldwide", "https://www.oneforma.com/", S_KNOWN),
    ("RWS TrainAI", "AI data annotation & evaluation", "Many countries", "https://www.rws.com/artificial-intelligence/train-ai-data-services/", S_SRCH),
    ("Toloka", "Microtasks & expert AI data", "Worldwide", "https://toloka.ai/", S_KNOWN),
    ("Prolific", "Paid research studies / AI tasks", "Selected countries", "https://www.prolific.com/", S_KNOWN),
    ("Clickworker", "Microtasks, data labeling", "Worldwide", "https://www.clickworker.com/", S_KNOWN),
    ("Welocalize / Lionbridge", "Localization, search rating, AI data", "Worldwide", "https://www.welocalize.com/careers/", S_KNOWN),
]: add("AI training & data annotation (remote contract)", n, w, r, u, s)

for n, w, r, u, s in [
    ("Boldly", "Premium remote executive assistants", "Mainly US", "https://boldly.com/careers/", S_SRCH),
    ("Remote Raven", "Places VAs in full-time remote roles", "Worldwide (Philippines, LatAm, Africa…)", "https://remoteraven.com/", S_SRCH),
    ("Virtual Staff 365", "Australian outsourcer, offshore teams", "Philippines, South Africa", "https://virtualstaff365.com.au/", S_SRCH),
    ("Remote CoWorker", "VA staffing", "Philippines, LatAm", "https://remotecoworker.com/", S_SRCH),
    ("Assist World", "VA agency serving US businesses", "Worldwide", "https://remowork.life/companies/assist-world", S_SRCH),
    ("20four7VA", "VA agency", "Worldwide (job boards list 'Anywhere')", "https://20four7va.com/", S_SRCH),
    ("Outsourcey", "Non-voice VA roles", "Worldwide", "https://outsourcey.com/", S_SRCH),
    ("Belay", "VAs, bookkeepers, social media managers", "US only", "https://belaysolutions.com/careers/", S_KNOWN),
    ("Time Etc", "VAs", "US & UK", "https://web.timeetc.com/", S_KNOWN),
    ("Wing Assistant", "Dedicated VAs", "Philippines, LatAm and others", "https://wingassistant.com/", S_KNOWN),
    ("Athena", "Executive assistants", "Philippines", "https://www.athena.com/", S_KNOWN),
    ("Stealth Agents", "VA outsourcing", "Worldwide", "https://stealthagents.com/", S_KNOWN),
    ("MyOutDesk", "Real-estate/medical VAs", "Philippines", "https://www.myoutdesk.com/", S_KNOWN),
    ("Cyberbacker", "VAs", "Philippines, LatAm, others", "https://cyberbacker.com/", S_KNOWN),
]: add("Virtual assistant agencies", n, w, r, u, s)

for n, w, r, u, s in [
    ("Wikimedia Foundation", "Non-profit behind Wikipedia; long-time work-from-anywhere leader", "Worldwide", "https://wikimediafoundation.org/about/jobs/", S_SRCH),
    ("Kraken", "Crypto exchange; FlexJobs top WFA employer", "Worldwide", "https://www.kraken.com/careers", S_SRCH),
    ("Chainlink Labs", "Web3 infrastructure", "Worldwide", "https://chainlinklabs.com/careers", S_SRCH),
    ("Xapo Bank", "Digital bank, remote-first", "Worldwide", "https://www.xapo.com/en/careers/", S_SRCH),
    ("FluentU", "Language learning; remote freelance roles", "Worldwide", "https://www.fluentu.com/careers/", S_SRCH),
    ("Supabase", "Open-source Postgres platform; team in 60+ countries", "Worldwide", "https://supabase.com/careers", S_SRCH),
    ("Cohere", "AI company hiring in many regions", "Many countries", "https://cohere.com/careers", S_SRCH),
    ("Coinbase", "Crypto; remote-first", "Selected countries", "https://www.coinbase.com/careers", S_SRCH),
    ("Canonical", "Ubuntu; fully remote", "Worldwide", "https://canonical.com/careers", S_KNOWN),
    ("Binance", "Crypto exchange", "Many countries", "https://www.binance.com/en/careers", S_KNOWN),
    ("Consensys", "Ethereum software", "Worldwide", "https://consensys.io/careers", S_KNOWN),
    ("PostHog", "Product analytics; all-remote", "Americas & Europe time zones", "https://posthog.com/careers", S_KNOWN),
    ("Preply / italki / Cambly", "Online tutoring marketplaces (teach languages remotely)", "Worldwide", "https://preply.com/en/teach", S_KNOWN),
    ("Rev / TranscribeMe / GoTranscript", "Transcription & captioning freelance", "Worldwide (varies)", "https://www.rev.com/freelancers", S_KNOWN),
]: add("Remote-first employers (not in GitHub dataset)", n, w, r, u, s)

# dedupe curated names against dataset
rit_names = {r["Company"].lower() for r in rit}
for c in C:
    c["Also in GitHub dataset?"] = "Yes" if c["Company"].lower() in rit_names else ""

BOARDS = [
    ("We Work Remotely", "https://weworkremotely.com/", "Filter: 'Anywhere in the World'"),
    ("Remote OK", "https://remoteok.com/remote-jobs?location=Worldwide", "Location = Worldwide"),
    ("Remotive", "https://remotive.com/", "Filter location 'Worldwide'"),
    ("Jobicy", "https://jobicy.com/", "Region filter 'Anywhere'"),
    ("Himalayas", "https://himalayas.app/jobs/worldwide", "Worldwide jobs page + company profiles show hiring countries"),
    ("Working Nomads", "https://www.workingnomads.com/jobs", "Location: Anywhere"),
    ("Remote Rocketship", "https://www.remoterocketship.com/country/worldwide/jobs/", "Has 'Anywhere in the World' pages per job type"),
    ("Matcha.fm", "https://matcha.fm/companies", "Startups hiring worldwide, by role (e.g. 102 hiring support WW)"),
    ("Wellfound (AngelList)", "https://wellfound.com/job-collections/work-from-anywhere-these-remote-tech-companies-are-hiring-worldwide", "Work-from-anywhere collection"),
    ("Jobgether", "https://jobgether.com/", "Shows exact countries each remote job accepts"),
    ("Remote.co", "https://remote.co/remote-jobs/", "Curated remote jobs"),
    ("FlexJobs", "https://www.flexjobs.com/", "Paid; annual 'Work-From-Anywhere' company ranking"),
    ("LinkedIn Jobs", "https://www.linkedin.com/jobs/", "Set Location = 'Worldwide' (or your country) + 'Remote' filter; search 'remote worldwide' / 'work from anywhere'"),
    ("Indeed", "https://www.indeed.com/", "Use your country's Indeed site + 'remote'; search 'worldwide' or 'anywhere'"),
    ("ZipRecruiter", "https://www.ziprecruiter.com/Jobs/Worldwide-Remote", "Mostly US; 'Worldwide Remote' search pages"),
    ("Reddit r/forhire, r/remotejs, r/digitalnomad, r/WorkOnline", "https://www.reddit.com/r/WorkOnline/", "Search 'hire worldwide' / 'any country'; check monthly hiring threads"),
    ("Outsource Accelerator directory", "https://www.outsourceaccelerator.com/directory/", "3,000+ BPO/outsourcing firms by country"),
    ("relocate.me", "https://relocate.me/", "Companies hiring internationally (with relocation)"),
]

SOURCES = [
    ("remoteintech/remote-jobs (GitHub, open-source list of ~890 remote companies)", "https://github.com/remoteintech/remote-jobs"),
    ("Outsite – remote companies hiring (2026)", "https://www.outsite.co/blog/remote-companies-hiring"),
    ("DevGlobalJobs – Top 50 work-from-anywhere companies 2026", "https://devglobaljobs.blogspot.com/2026/03/top-50-companies-hiring-work-from.html"),
    ("jobrise.io – 50 companies hiring globally", "https://jobrise.io/en/blog/remote-jobs-us-50-companies-hiring-globally/"),
    ("Wellfound – work from anywhere collection", "https://wellfound.com/job-collections/work-from-anywhere-these-remote-tech-companies-are-hiring-worldwide"),
    ("dev.to – 36 companies hiring globally", "https://dev.to/wceolin/36-companies-hiring-globally-42d2"),
    ("Teamblind – companies hiring remote work from anywhere", "https://www.teamblind.com/post/companies-hiring-remote-work-from-anywhere-0gtpdffg"),
    ("FlexJobs – Top 30 work-from-anywhere companies", "https://www.flexjobs.com/blog/post/work-from-anywhere-jobs-increase-118"),
    ("Outsource Accelerator – top remote companies", "https://www.outsourceaccelerator.com/articles/top-remote-companies/"),
    ("Retail Insider – 10 best BPO companies", "https://retail-insider.com/articles/2025/09/the-10-best-bpo-companies-in-2025-and-how-to-choose-the-right-one/"),
    ("HireInSouth – best BPO companies", "https://www.hireinsouth.com/post/best-business-process-outsourcing-companies"),
    ("Owlapply – companies hiring remote customer service 2026", "https://owlapply.com/en/blog/top-companies-hiring-remote-customer-service"),
    ("Matcha – startups hiring support worldwide", "https://matcha.fm/companies/customer-support/ww"),
    ("Remote Rocketship – worldwide support jobs", "https://www.remoterocketship.com/country/worldwide/jobs/customer-support/"),
    ("Codersera – Toptal alternatives 2026", "https://codersera.com/blog/toptal-alternatives-2026/"),
    ("1840 & Co – Andela alternatives", "https://www.1840andco.com/blog/andela-alternatives"),
    ("The Interview Guys – AI data labeling jobs 2026", "https://blog.theinterviewguys.com/?p=11940"),
    ("ZipRecruiter – AI data annotation remote", "https://www.ziprecruiter.com/Jobs/Ai-Data-Annotation-Jobs-Remote"),
    ("servicelist.io – companies hiring virtual assistants", "https://servicelist.io/article/companies-hiring-virtual-assistants"),
    ("wfa.team – work-from-anywhere policies", "https://wfa.team/blog/work-from-anywhere-jobs-the-companies-allowing-work-from-anywhere/"),
    ("relocate.me – companies that hire internationally", "https://relocate.me/blog/?p=2443"),
]

# ---------- Workbook ----------
F = "Arial"
HDR = PatternFill("solid", start_color="1F3864")
wb = Workbook()

def write_sheet(ws, headers, rows, widths, table_name):
    ws.append(headers)
    for r in rows: ws.append([r[h] if isinstance(r, dict) else r[i] for i, h in enumerate(headers)])
    for c in ws[1]:
        c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = HDR
        c.alignment = Alignment(vertical="center", wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name=F, size=10)
            c.alignment = Alignment(vertical="top", wrap_text=True)
            if isinstance(c.value, str) and c.value.startswith("http"):
                c.hyperlink = c.value; c.font = Font(name=F, size=10, color="0563C1", underline="single")
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"
    t = Table(displayName=table_name, ref=f"A1:{get_column_letter(len(headers))}{ws.max_row}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)

# Summary
ws = wb.active; ws.title = "Summary"
ws["A1"] = "Companies that hire worldwide + outsourcing companies"; ws["A1"].font = Font(name=F, bold=True, size=14)
ws["A2"] = "Compiled 2026-11-08. Always confirm the countries a job accepts on the company's careers page before applying."
ws["A2"].font = Font(name=F, italic=True, size=10)
ws["A4"], ws["B4"] = "Sheet / breakdown", "Count"
for c in (ws["A4"], ws["B4"]): c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = HDR
rows = [("Remote companies (GitHub dataset) – total", "=COUNTA('Remote Companies'!A2:A2000)")]
for reg in region_order:
    rows.append((f"   hiring region: {reg}", f"=COUNTIF('Remote Companies'!B2:B2000,\"{reg}\")"))
rows.append(("Outsourcing, talent networks, EOR, marketplaces, AI data, VA agencies – total", "=COUNTA('Outsourcing & Platforms'!A2:A1000)"))
cats = []
for c in C:
    if c["Category"] not in cats: cats.append(c["Category"])
for cat in cats:
    rows.append((f"   {cat}", f"=COUNTIF('Outsourcing & Platforms'!A2:A1000,\"{cat}\")"))
rows.append(("Job boards with worldwide filters", "=COUNTA('Job Boards'!A2:A500)"))
for i, (a, b) in enumerate(rows, 5):
    ws.cell(i, 1, a).font = Font(name=F, size=10, bold=not a.startswith("   "))
    ws.cell(i, 2, b).font = Font(name=F, size=10)
n = 5 + len(rows) + 1
notes = [
    "How to use:",
    "1) 'Remote Companies' – filter column B to 'Worldwide' for companies that hire from any country (405).",
    "2) 'Outsourcing & Platforms' – BPO/call centres, dev outsourcing, talent networks, EOR platforms, freelance marketplaces, AI-data and VA agencies.",
    "3) 'Job Boards' – where to search live 'anywhere in the world' listings (incl. LinkedIn/Indeed/ZipRecruiter/Reddit search tips).",
    "Caveats: LinkedIn, Indeed and ZipRecruiter block automated scraping (login walls + terms of service), so they were covered via public",
    "search results rather than scraped. Policies change: GitHub entries carry a 'Last updated in source' date – older entries need re-checking.",
    "'Where they hire' in the curated sheet is a summary from public info and may be incomplete; 'Found via' says where the lead came from.",
]
for i, t in enumerate(notes): ws.cell(n + i, 1, t).font = Font(name=F, size=10, bold=(i == 0))
ws.column_dimensions["A"].width = 95; ws.column_dimensions["B"].width = 10

ws = wb.create_sheet("Remote Companies")
write_sheet(ws, list(rit[0].keys()), rit, [28, 22, 16, 12, 30, 50, 34, 40, 14], "RemoteCompanies")

ws = wb.create_sheet("Outsourcing & Platforms")
hdr = ["Category", "Company", "What they do / roles", "Where they hire (verify)", "Careers / sign-up", "Found via", "Also in GitHub dataset?"]
write_sheet(ws, hdr, C, [34, 32, 50, 44, 44, 26, 12], "Outsourcing")

ws = wb.create_sheet("Job Boards")
write_sheet(ws, ["Board / site", "URL", "How to find worldwide roles"], BOARDS, [40, 60, 70], "JobBoards")

ws = wb.create_sheet("Sources")
write_sheet(ws, ["Source", "URL"], SOURCES, [70, 90], "Sources")

wb.save(OUT)

# CSVs too
d = os.path.dirname(OUT)
with open(os.path.join(d, "worldwide_remote_companies.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rit[0].keys())); w.writeheader(); w.writerows(r for r in rit if r["Hiring region"] == "Worldwide")
with open(os.path.join(d, "outsourcing_and_platforms.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=hdr); w.writeheader(); w.writerows(C)
print(len(rit), sum(r["Hiring region"] == "Worldwide" for r in rit), len(C))
