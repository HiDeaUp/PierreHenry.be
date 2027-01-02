# PierreHenry.be

Personal website of **Pierre-Henry Soria**, an AI consultant, senior software engineer and technical problem solver based in **Wellington, New Zealand**.

<p align="center">
  <a href="https://www.pierrehenry.be/">
    <img src="./static/img/pierre-henry-working-on-software.webp" alt="Pierre-Henry Soria working on software" width="520" />
  </a>
</p>

<p align="center">
  <a href="https://www.pierrehenry.be/"><img alt="Website" src="https://img.shields.io/badge/Website-Visit-102a43?logo=googlechrome&logoColor=white" /></a>
  <a href="https://github.com/pH-7"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-pH--7-181717?logo=github&logoColor=white" /></a>
  <a href="https://www.linkedin.com/in/ph7enry/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?logo=linkedin&logoColor=white" /></a>
  <a href="https://bsky.app/profile/pierrehenry.dev"><img alt="Bluesky" src="https://img.shields.io/badge/Bluesky-Follow-0285FF?logo=bluesky&logoColor=white" /></a>
  <a href="https://www.youtube.com/@pH7Programming"><img alt="Programming YouTube channel" src="https://img.shields.io/badge/YouTube-Programming-FF0000?logo=youtube&logoColor=white" /></a>
  <a href="https://dev.to/pierre"><img alt="DEV Community" src="https://img.shields.io/badge/DEV-Articles-0A0A0A?logo=devdotto&logoColor=white" /></a>
  <a href="https://x.com/phenrysay"><img alt="X" src="https://img.shields.io/badge/X-Updates-000000?logo=x&logoColor=white" /></a>
  <a href="https://www.udemy.com/user/pierresoria/"><img alt="Udemy" src="https://img.shields.io/badge/Udemy-Courses-A435F0?logo=udemy&logoColor=white" /></a>
</p>

## About me

I'm a senior software engineer with 14 years of experience building and improving production software. My work spans full-stack product engineering, software architecture, complex integrations, reliability and practical AI. I've worked across healthcare, food technology, financial services and SaaS.

I work with founders, product teams and engineering leaders on focused consulting and contract engagements in New Zealand, Australia and remotely. When the usual approach fails, I question assumptions, explore alternatives and test what is feasible. I care about solving the right problem and delivering software that can be maintained.

**Engineering focus:** TypeScript, Node.js, React, React Native, APIs, SQL, AWS, software architecture and AI engineering.

## Public work

- [pH7Builder](https://github.com/pH7Software/pH7-Social-Dating-CMS): long-running open-source community software.
- [ToucanDB](https://github.com/ToucanDB/ToucanDB): local-first vector database for search and retrieval.
- [pH7Console](https://github.com/EfficientTools/pH7Console): privacy-focused developer tooling with local AI.
- [SucceedAI](https://github.com/SucceedAI/macOS-Desktop-App): on-device AI writing assistant.

I also share engineering knowledge through my [technical blog](https://blog.pierrehenry.be/), [programming YouTube channel](https://www.youtube.com/@pH7Programming) and [Udemy courses](https://www.udemy.com/user/pierresoria/).

## Work with me

For freelance software engineering, consulting, technical leadership or AI integration work, see [my consulting services](https://www.pierrehenry.be/work-with-me.html) or [get in touch](mailto:pierre@pierrehenry.dev).

## Professional downloads

Edit the two HTML sources in [tools/professional-pdfs](./tools/professional-pdfs/). The print stylesheet uses the site's colours and typography, and both sources use the existing portrait. The downloads are two A4 pages each.

Regenerate both PDFs with `bash tools/professional-pdfs/render.sh`. The script uses Chrome and Python 3. Set `CHROME_BIN` if Chrome or Chromium is installed outside the default macOS path. Review both pages of each PDF before committing the sources and regenerated downloads in `static/pdf/`.

## Publication checks

Only the reviewed public Markdown files listed in `tools/check-publication-boundary.py` may be tracked. Keep working notes and client material outside the published tree.

Enable the local checks in a new checkout with `git config core.hooksPath .githooks`. Run `python3 tools/check-publication-boundary.py` to check the index. GitHub Actions also checks publication paths in incoming commits. Review the contents of public files before publishing, as path checks cannot detect confidential text inside an approved file.
