# Praktikum Data Engineering

## Einleitung

Das Projekt umfasst folgende Schritte:
Extrahierung aus LastFM, Musicbrainz, The Million Song Dataset und Spotify
Laden in ein selbst-kreiertes Datenbankschema (DWH-ähnlich)
Verwendete Technologien: Apache Flink (Pyflink), Pandas & Polars Python-Library (zum Vergleich), SQL-Datenbank

Veranstaltungsteilnehmer:
Prof. Dr. Fabian Panse
Nguyen, Thao Dat
Seo, Jihye
Thorwarth, Jacob

Notwendige Libraries für Python:
Pyflink
Polars
Pandas
LastFM API
requests
SQL-Connector (abhängig von dem Dialekt)

Ist pip installiert, diese Zeile ins Terminal eingeben: \\
pip install apache-flink pandas polars pylast requests requests_cache json <SQL-connector>


## Collaborate with your team

- [ ] [Invite team members and collaborators](https://docs.gitlab.com/ee/user/project/members/)
- [ ] [Create a new merge request](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)
- [ ] [Automatically close issues from merge requests](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#closing-issues-automatically)
- [ ] [Enable merge request approvals](https://docs.gitlab.com/ee/user/project/merge_requests/approvals/)
- [ ] [Set auto-merge](https://docs.gitlab.com/ee/user/project/merge_requests/merge_when_pipeline_succeeds.html)

## Test and Deploy

Use the built-in continuous integration in GitLab.

- [ ] [Get started with GitLab CI/CD](https://docs.gitlab.com/ee/ci/quick_start/index.html)
- [ ] [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/ee/user/application_security/sast/)
- [ ] [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/ee/topics/autodevops/requirements.html)
- [ ] [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/ee/user/clusters/agent/)
- [ ] [Set up protected environments](https://docs.gitlab.com/ee/ci/environments/protected_environments.html)


## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.
