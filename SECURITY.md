# Security policy

## Supported versions

| Version | Supported |
| --- | --- |
| 1.x | ✅ |
| Below 1.0 | ❌ |

## Reporting a vulnerability

Please don't open a public issue for security problems.

Report privately through GitHub instead: go to the **Security** tab of this repo and choose **Report a vulnerability**. Include what you found, the steps to reproduce it and the version you used.

You'll get a reply within 7 days. If the report is confirmed, a fix will follow as soon as practical, and you'll be credited unless you'd rather not be.

## Scope

CVLens is a local tool. It reads CV files you give it, extracts their text with pdfplumber and python-docx, and analyses that text with spaCy. It makes no network calls, runs no code from the files and writes nothing to disk.

CVs contain personal data, so CVLens keeps everything on your machine. If you build a web service on top of it, you are responsible for how uploaded CVs are stored and deleted.

The most useful reports are about a crafted PDF or DOCX that makes CVLens hang, use excessive memory, or read or write outside the file it was given. Files over 10 MB are refused as a first line of defence.

Vulnerabilities in dependencies are tracked by Dependabot and a `pip-audit` scan in CI. If you spot one before they do, a report is still welcome.
