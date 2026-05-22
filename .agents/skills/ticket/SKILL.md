---
name: ticket
description: Fetch a NICOS ticket from the issue tracker
---

## When to use

Use me when you need to know what a NICOS ticket contains.

## How it works

- NICOS tickets (also called issues) are stored in a Redmine instance at
  https://redmine-forge.frm2.tum.de/
- To check a certain ticket, fetch its data using the Redmine JSON API, including
  metadata (status, target version, assignee), body content and comments.
- Our Jenkins will automatically reference Gerrit patchsets that fix a ticket.
  When working on a ticket, it is a good idea to check an existing patch first.
