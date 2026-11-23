#!/usr/bin/env python3
"""Generate data/tools.json from the curated seed list below.
Descriptions are short, original, factual summaries written for this project.
Star counts are omitted unless verified on a public page at fetch time
(2026-11-22) -- per project policy, never invent a star count.
Repository/website URLs are the projects' well-known public addresses.
"""
import json, pathlib
# fmt: name, slug, category, license, repo, website, [alternative-to], description
T = [
 ("Ollama","ollama","AI & Machine Learning","MIT","https://github.com/ollama/ollama","https://ollama.com",["ChatGPT"],"Run large language models locally on your own machine with a simple command-line and API."),
 ("Open WebUI","open-webui","AI & Machine Learning","BSD-3-Clause","https://github.com/open-webui/open-webui","https://openwebui.com",["ChatGPT"],"A self-hosted chat interface for local and cloud language models, with user accounts and plugins."),
 ("Langflow","langflow","AI & Machine Learning","MIT","https://github.com/langflow-ai/langflow","https://www.langflow.org",["ChatGPT"],"Visual builder for AI agents and retrieval pipelines, backed by Python and a drag-and-drop canvas."),
 ("Dify","dify","AI & Machine Learning","Apache-2.0","https://github.com/langgenius/dify","https://dify.ai",["ChatGPT"],"Platform for building and running LLM applications visually, with RAG, agents and observability built in."),
 ("Flowise","flowise","AI & Machine Learning","Apache-2.0","https://github.com/FlowiseAI/Flowise","https://flowiseai.com",["ChatGPT"],"Drag-and-drop tool for building LangChain-based chatbots and LLM flows without heavy coding."),
 ("LibreChat","librechat","AI & Machine Learning","MIT","https://github.com/danny-avila/LibreChat","https://www.librechat.ai",["ChatGPT"],"A ChatGPT-style interface that can talk to many model providers, with conversations you host yourself."),
 ("AnythingLLM","anythingllm","AI & Machine Learning","MIT","https://github.com/Mintplex-Labs/anything-llm","https://anythingllm.com",["ChatGPT"],"Chat with your documents using local or cloud models, in a private self-hosted workspace."),
 ("LocalAI","localai","AI & Machine Learning","MIT","https://github.com/mudler/LocalAI","https://localai.io",["ChatGPT"],"A drop-in local AI API that runs models on consumer hardware without a GPU requirement."),
 ("Plausible","plausible","Web & Product Analytics","AGPL-3.0","https://github.com/plausible/analytics","https://plausible.io",["Google Analytics"],"Lightweight, privacy-friendly web analytics with no cookies and a simple one-page dashboard."),
 ("Umami","umami","Web & Product Analytics","MIT","https://github.com/umami-software/umami","https://umami.is",["Google Analytics"],"Simple, fast, privacy-focused website analytics you can self-host in minutes."),
 ("Matomo","matomo","Web & Product Analytics","GPL-3.0","https://github.com/matomo-org/matomo","https://matomo.org",["Google Analytics"],"A full-featured analytics platform that gives you complete ownership of your visitor data."),
 ("PostHog","posthog","Web & Product Analytics","MIT","https://github.com/PostHog/posthog","https://posthog.com",["Google Analytics","Mixpanel"],"Product analytics, session replay, feature flags and experiments in one self-hostable platform."),
 ("OpenPanel","openpanel","Web & Product Analytics","AGPL-3.0","https://github.com/Openpanel-dev/openpanel","https://openpanel.dev",["Google Analytics","Mixpanel"],"Cookie-free web and product analytics covering events, funnels and retention, with self-hosting."),
 ("Twenty","twenty","CRM & Sales","AGPL-3.0","https://github.com/twentyhq/twenty","https://twenty.com",["Salesforce","HubSpot"],"A modern CRM with a clean interface, custom objects and workflows, built to be self-hosted."),
 ("Monica","monica","CRM & Sales","AGPL-3.0","https://github.com/monicahq/monica","https://www.monicahq.com",["Salesforce"],"A personal CRM for remembering details about friends, family and professional contacts."),
 ("Krayin","krayin","CRM & Sales","MIT","https://github.com/krayin/laravel-crm","https://krayincrm.com",["Salesforce","HubSpot"],"A Laravel-based CRM for managing leads, pipelines and quotes for small and mid-sized teams."),
 ("Plane","plane","Project & Work Management","AGPL-3.0","https://github.com/makeplane/plane","https://plane.so",["Linear","Jira","Asana"],"Issue tracking, cycles and roadmaps for product teams, in a fast modern interface."),
 ("OpenProject","openproject","Project & Work Management","GPL-3.0","https://github.com/opf/openproject","https://www.openproject.org",["Jira","Asana","Microsoft Project"],"Project planning with Gantt charts, boards, time tracking and team collaboration."),
 ("Focalboard","focalboard","Project & Work Management","MIT","https://github.com/mattermost/focalboard","https://www.focalboard.com",["Trello","Asana","Notion"],"Kanban boards and task cards for teams and personal projects, as a desktop or server app."),
 ("Vikunja","vikunja","Project & Work Management","AGPL-3.0","https://github.com/go-vikunja/vikunja","https://vikunja.io",["Trello","Asana","Todoist"],"A to-do and project app with lists, Kanban, Gantt and calendar views, made to self-host."),
 ("Taiga","taiga","Project & Work Management","MPL-2.0","https://github.com/taigaio/taiga","https://taiga.io",["Jira","Asana"],"Agile project management with Scrum and Kanban, issue tracking and a wiki for teams."),
 ("Mattermost","mattermost","Collaboration & Communication","AGPL-3.0","https://github.com/mattermost/mattermost","https://mattermost.com",["Slack","Microsoft Teams"],"Secure team messaging with channels, threads and file sharing, run on your own servers."),
 ("Rocket.Chat","rocketchat","Collaboration & Communication","MIT","https://github.com/RocketChat/Rocket.Chat","https://www.rocket.chat",["Slack","Microsoft Teams"],"Team chat with channels, video calls and omnichannel customer messaging, self-hosted."),
 ("Zulip","zulip","Collaboration & Communication","Apache-2.0","https://github.com/zulip/zulip","https://zulip.com",["Slack"],"Team chat organised by topic threads, designed for distributed teams across time zones."),
 ("Element","element","Collaboration & Communication","AGPL-3.0","https://github.com/element-hq/element-web","https://element.io",["Slack","WhatsApp"],"A secure messenger built on the Matrix protocol, with end-to-end encryption and federation."),
 ("Jitsi Meet","jitsi-meet","Collaboration & Communication","Apache-2.0","https://github.com/jitsi/jitsi-meet","https://jitsi.org",["Zoom","Google Meet"],"Video conferencing that runs in the browser, with no account needed for participants."),
 ("BigBlueButton","bigbluebutton","Collaboration & Communication","LGPL-3.0","https://github.com/bigbluebutton/bigbluebutton","https://bigbluebutton.org",["Zoom"],"Virtual classroom and conferencing with whiteboard, breakout rooms and recording."),
 ("Discourse","discourse","Community & Social","GPL-2.0","https://github.com/discourse/discourse","https://www.discourse.org",["Reddit"],"Modern forum software for community discussion, with moderation and trust levels built in."),
 ("WordPress","wordpress","Content Management Systems (CMS)","GPL-2.0","https://github.com/WordPress/WordPress","https://wordpress.org",["Wix","Squarespace"],"The widely used publishing platform for blogs and websites, with a huge theme and plugin ecosystem."),
 ("Ghost","ghost","Content Management Systems (CMS)","MIT","https://github.com/TryGhost/Ghost","https://ghost.org",["Substack","Medium"],"A publishing platform for blogs and newsletters, with memberships and paid subscriptions built in."),
 ("Strapi","strapi","Content Management Systems (CMS)","MIT","https://github.com/strapi/strapi","https://strapi.io",["Contentful"],"A headless CMS that lets you manage content and deliver it through APIs to any frontend."),
 ("Directus","directus","Content Management Systems (CMS)","BSL-1.1","https://github.com/directus/directus","https://directus.io",["Contentful"],"Turns any SQL database into a headless CMS with an admin app and instant APIs."),
 ("Payload","payload","Content Management Systems (CMS)","MIT","https://github.com/payloadcms/payload","https://payloadcms.com",["Contentful"],"A Next.js-native headless CMS and app framework with an admin panel in your own codebase."),
]
T += [
 ("Penpot","penpot","Design & Prototyping","MPL-2.0","https://github.com/penpot/penpot","https://penpot.app",["Figma"],"Design and prototyping for product teams, with vector editing and developer handoff in the browser."),
 ("Excalidraw","excalidraw","Design & Prototyping","MIT","https://github.com/excalidraw/excalidraw","https://excalidraw.com",["Miro"],"A virtual whiteboard with a hand-drawn look, for sketching diagrams and wireframes collaboratively."),
 ("GIMP","gimp","Photo & Video Editors","GPL-3.0","https://gitlab.gnome.org/GNOME/gimp","https://www.gimp.org",["Adobe Photoshop"],"A full image editor for retouching, composition and graphics work on desktop."),
 ("Inkscape","inkscape","Design & Prototyping","GPL-3.0","https://gitlab.com/inkscape/inkscape","https://inkscape.org",["Adobe Illustrator"],"A vector graphics editor for logos, illustrations and diagrams using the SVG format."),
 ("Krita","krita","Photo & Video Editors","GPL-3.0","https://invent.kde.org/graphics/krita","https://krita.org",["Adobe Photoshop"],"Digital painting software made for illustrators and concept artists, with brush engines and animation."),
 ("Blender","blender","Design & Prototyping","GPL-3.0","https://github.com/blender/blender","https://www.blender.org",["Autodesk Maya"],"A complete 3D creation suite for modelling, animation, rendering and video editing."),
 ("VSCodium","vscodium","Developer Tools","MIT","https://github.com/VSCodium/vscodium","https://vscodium.com",["Visual Studio Code"],"A community build of VS Code made from open source, without Microsoft's telemetry and branding."),
 ("GitLab","gitlab","Developer Tools","MIT","https://gitlab.com/gitlab-org/gitlab","https://about.gitlab.com",["GitHub"],"A complete DevOps platform with git hosting, CI/CD and issue tracking in one application."),
 ("Gitea","gitea","Developer Tools","MIT","https://github.com/go-gitea/gitea","https://gitea.com",["GitHub"],"A lightweight self-hosted git service with pull requests, issues and package registries."),
 ("Hoppscotch","hoppscotch","Developer Tools","MIT","https://github.com/hoppscotch/hoppscotch","https://hoppscotch.io",["Postman"],"An API development tool for building and testing requests, in the browser or self-hosted."),
 ("code-server","code-server","Developer Tools","MIT","https://github.com/coder/code-server","https://coder.com",["Visual Studio Code"],"Run VS Code on a remote server and use it from any browser or device."),
 ("Coolify","coolify","Infrastructure & Operations","Apache-2.0","https://github.com/coollabsio/coolify","https://coolify.io",["Heroku","Netlify"],"Self-host applications, databases and services on your own servers with a simple dashboard."),
 ("Portainer","portainer","Infrastructure & Operations","Zlib","https://github.com/portainer/portainer","https://www.portainer.io",["Docker Desktop"],"A web interface for managing Docker, Swarm and Kubernetes containers and stacks."),
 ("Dokku","dokku","Infrastructure & Operations","MIT","https://github.com/dokku/dokku","https://dokku.com",["Heroku"],"A tiny PaaS you run yourself: push code with git and Dokku builds and runs it."),
 ("Prometheus","prometheus","Infrastructure & Operations","Apache-2.0","https://github.com/prometheus/prometheus","https://prometheus.io",["Datadog","New Relic"],"Monitoring and alerting that collects metrics from services and stores them as time series."),
 ("Grafana","grafana","Infrastructure & Operations","AGPL-3.0","https://github.com/grafana/grafana","https://grafana.com",["Datadog","Tableau"],"Dashboards and visualisation for metrics, logs and traces from many data sources."),
 ("Supabase","supabase","Databases","Apache-2.0","https://github.com/supabase/supabase","https://supabase.com",["Firebase"],"A Postgres-based backend platform with auth, storage, realtime and APIs out of the box."),
 ("Appwrite","appwrite","Databases","BSD-3-Clause","https://github.com/appwrite/appwrite","https://appwrite.io",["Firebase"],"A self-hosted backend server with databases, auth, storage and functions for apps."),
 ("PocketBase","pocketbase","Databases","MIT","https://github.com/pocketbase/pocketbase","https://pocketbase.io",["Firebase"],"A backend in a single file, with a realtime database, auth and an admin dashboard."),
 ("NocoDB","nocodb","Databases","AGPL-3.0","https://github.com/nocodb/nocodb","https://nocodb.com",["Airtable"],"Turns databases into spreadsheet-style smart tables, with views, forms and APIs."),
 ("Baserow","baserow","Databases","MIT","https://gitlab.com/baserow/baserow","https://baserow.io",["Airtable"],"A no-code database and app builder you can self-host, with spreadsheet-style tables."),
 ("ERPNext","erpnext","Finance & Accounting","GPL-3.0","https://github.com/frappe/erpnext","https://erpnext.com",["SAP","NetSuite","Salesforce"],"A complete ERP covering accounting, inventory, HR, CRM and manufacturing for businesses."),
 ("Firefly III","firefly-iii","Finance & Accounting","AGPL-3.0","https://github.com/firefly-iii/firefly-iii","https://www.firefly-iii.org",["Mint","YNAB"],"A personal finance manager for tracking budgets, expenses and accounts, self-hosted."),
 ("Actual Budget","actual-budget","Finance & Accounting","MIT","https://github.com/actualbudget/actual","https://actualbudget.org",["YNAB","Mint"],"A fast, local-first budgeting app based on envelope budgeting, with optional sync."),
 ("Akaunting","akaunting","Finance & Accounting","GPL-3.0","https://github.com/akaunting/akaunting","https://akaunting.com",["QuickBooks","Xero"],"Accounting software for small businesses, with invoicing, expenses and reporting."),
 ("Invoice Ninja","invoice-ninja","Finance & Accounting","Elastic-2.0","https://github.com/invoiceninja/invoiceninja","https://invoiceninja.com",["QuickBooks","FreshBooks"],"Invoicing, payments, expenses and time tracking for freelancers and small businesses."),
 ("Mautic","mautic","Marketing & Customer Engagement","GPL-3.0","https://github.com/mautic/mautic","https://mautic.org",["HubSpot","Mailchimp"],"Marketing automation with email campaigns, landing pages, forms and lead scoring."),
 ("listmonk","listmonk","Marketing & Customer Engagement","AGPL-3.0","https://github.com/knadh/listmonk","https://listmonk.app",["Mailchimp"],"A fast, self-hosted newsletter and mailing list manager that runs as a single binary."),
 ("Postiz","postiz","Marketing & Customer Engagement","AGPL-3.0","https://github.com/gitroomhq/postiz-app","https://postiz.com",["Buffer","Hootsuite"],"Schedule and publish social media posts across many networks from one self-hosted tool."),
 ("Jellyfin","jellyfin","Media & Streaming","GPL-2.0","https://github.com/jellyfin/jellyfin","https://jellyfin.org",["Plex","Netflix"],"A media server that streams your movies, shows and music to apps on every platform."),
 ("Navidrome","navidrome","Media & Streaming","GPL-3.0","https://github.com/navidrome/navidrome","https://www.navidrome.org",["Spotify"],"A personal music server and streamer, compatible with Subsonic clients."),
 ("OBS Studio","obs-studio","Media & Streaming","GPL-2.0","https://github.com/obsproject/obs-studio","https://obsproject.com",["Streamlabs"],"Live streaming and screen recording software used by creators on every platform."),
 ("Audacity","audacity","Media & Streaming","GPL-3.0","https://github.com/audacity/audacity","https://www.audacityteam.org",["Adobe Audition"],"A multi-track audio editor and recorder for podcasts, music and sound work."),
 ("PeerTube","peertube","Media & Streaming","AGPL-3.0","https://github.com/Chocobozzz/PeerTube","https://joinpeertube.org",["YouTube","Vimeo"],"A decentralised video platform where instances host and federate their own videos."),
 ("Kdenlive","kdenlive","Photo & Video Editors","GPL-3.0","https://invent.kde.org/multimedia/kdenlive","https://kdenlive.org",["Adobe Premiere Pro"],"A non-linear video editor with multi-track editing, effects and titles."),
]
T += [
 ("AppFlowy","appflowy","Note Taking & Knowledge Management","AGPL-3.0","https://github.com/AppFlowy-IO/AppFlowy","https://appflowy.io",["Notion"],"A workspace app for notes, tasks and wikis, designed as a private Notion alternative."),
 ("Joplin","joplin","Note Taking & Knowledge Management","AGPL-3.0","https://github.com/laurent22/joplin","https://joplinapp.org",["Evernote","Notion"],"Note-taking with end-to-end encrypted sync, notebooks, tags and web clipping."),
 ("Logseq","logseq","Note Taking & Knowledge Management","AGPL-3.0","https://github.com/logseq/logseq","https://logseq.com",["Notion","Roam Research"],"A local-first outliner for notes and knowledge, built around daily journals and links."),
 ("Trilium","trilium","Note Taking & Knowledge Management","AGPL-3.0","https://github.com/TriliumNext/Trilium","https://triliumnext.github.io",["Evernote"],"A hierarchical note app for large personal knowledge bases, with encryption and scripting."),
 ("LibreOffice","libreoffice","Office Suites","MPL-2.0","https://github.com/LibreOffice/core","https://www.libreoffice.org",["Microsoft Office","Google Docs"],"A complete office suite with documents, spreadsheets, presentations and drawings."),
 ("ONLYOFFICE","onlyoffice","Office Suites","AGPL-3.0","https://github.com/ONLYOFFICE/DocumentServer","https://www.onlyoffice.com",["Microsoft Office","Google Docs"],"Online document editors for text, spreadsheets and presentations, for teams to self-host."),
 ("Nextcloud","nextcloud","File Management & Sync","AGPL-3.0","https://github.com/nextcloud/server","https://nextcloud.com",["Google Drive","Dropbox","Microsoft Office"],"Self-hosted file storage and collaboration, with calendar, contacts, docs and apps."),
 ("Immich","immich","Photo & Video Editors","AGPL-3.0","https://github.com/immich-app/immich","https://immich.app",["Google Photos"],"Self-hosted photo and video backup with a fast mobile app, search and sharing."),
 ("PhotoPrism","photoprism","Photo & Video Editors","AGPL-3.0","https://github.com/photoprism/photoprism","https://www.photoprism.app",["Google Photos"],"A photo library app that organises and browses your collection with AI tagging, self-hosted."),
 ("Bitwarden","bitwarden","Password & Secret Management","AGPL-3.0","https://github.com/bitwarden/server","https://bitwarden.com",["LastPass","1Password"],"A password manager for individuals and teams, with apps everywhere and self-hosting."),
 ("KeePassXC","keepassxc","Password & Secret Management","GPL-3.0","https://github.com/keepassxreboot/keepassxc","https://keepassxc.org",["LastPass","1Password"],"An offline password manager that stores your vault in an encrypted local file."),
 ("Pi-hole","pi-hole","Security & Privacy","EUPL-1.2","https://github.com/pi-hole/pi-hole","https://pi-hole.net",["Google DNS"],"Network-wide ad and tracker blocking that runs on your own hardware as a DNS server."),
 ("Chatwoot","chatwoot","Customer Support & Success","MIT","https://github.com/chatwoot/chatwoot","https://www.chatwoot.com",["Intercom","Zendesk"],"Customer support with a shared inbox for website chat, email and social channels."),
 ("Zammad","zammad","Customer Support & Success","AGPL-3.0","https://github.com/zammad/zammad","https://zammad.org",["Zendesk","Freshdesk"],"A helpdesk and ticketing system for support teams, with automation and reporting."),
 ("Fider","fider","Customer Support & Success","AGPL-3.0","https://github.com/getfider/fider","https://fider.io",["Canny","UserVoice"],"Collect and prioritise customer feedback and feature requests on a self-hosted board."),
 ("n8n","n8n","Automation","Other","https://github.com/n8n-io/n8n","https://n8n.io",["Zapier","Make"],"Workflow automation connecting hundreds of apps, with a visual editor and self-hosting."),
 ("Activepieces","activepieces","Automation","MIT","https://github.com/activepieces/activepieces","https://www.activepieces.com",["Zapier","Make"],"No-code automation for connecting apps and moving data between them, self-hostable."),
 ("Windmill","windmill","Automation","AGPL-3.0","https://github.com/windmill-labs/windmill","https://www.windmill.dev",["Zapier","Retool"],"Turn scripts into workflows, internal tools and scheduled jobs for engineering teams."),
 ("Node-RED","node-red","Automation","Apache-2.0","https://github.com/node-red/node-red","https://nodered.org",["Zapier"],"Flow-based automation wiring together devices, APIs and online services."),
 ("Cal.com","cal-com","Scheduling & Event Management","AGPL-3.0","https://github.com/calcom/cal.com","https://cal.com",["Calendly"],"Scheduling links and booking pages for individuals and teams, with calendar sync."),
 ("Formbricks","formbricks","Forms & Surveys","AGPL-3.0","https://github.com/formbricks/formbricks","https://formbricks.com",["Typeform","SurveyMonkey"],"In-app and website surveys for product and customer experience feedback, self-hosted."),
 ("Documenso","documenso","Document Management & E-Signatures","AGPL-3.0","https://github.com/documenso/documenso","https://documenso.com",["DocuSign"],"Send and sign documents electronically, on a platform you can host yourself."),
 ("Medusa","medusa","E-commerce Platforms","MIT","https://github.com/medusajs/medusa","https://medusajs.com",["Shopify"],"A headless commerce platform for building custom online stores with your own frontend."),
 ("WooCommerce","woocommerce","E-commerce Platforms","GPL-3.0","https://github.com/woocommerce/woocommerce","https://woocommerce.com",["Shopify"],"An e-commerce plugin that turns a WordPress site into a full online store."),
 ("Saleor","saleor","E-commerce Platforms","BSD-3-Clause","https://github.com/saleor/saleor","https://saleor.io",["Shopify"],"A GraphQL-first headless commerce platform for fast, custom storefronts."),
]

def main():
    tools=[]
    for name, slug, cat, lic, repo, web, alts, desc in T:
        tools.append({"name":name,"slug":slug,"category":cat,"license":lic,
                      "repository":repo,"website":web,"alternative_to":alts,
                      "description":desc})
    out = pathlib.Path(__file__).parent/"data"/"tools.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"data_date":"2026-11-22","tools":tools}, indent=1), encoding="utf-8")
    cats = sorted({t["category"] for t in tools})
    alts = sorted({a for t in tools for a in t["alternative_to"]})
    print(f"tools={len(tools)} categories={len(cats)} alternatives={len(alts)}")
    print("categories:", cats)
    print("alternatives:", alts)

if __name__=="__main__":
    main()
