<img src="assets/banner.svg" alt="Ismail Dogan, Software Engineer. Payments, distributed systems and AI." width="100%">

## Hi there, I'm Ismail 👋

- 🏢 I am a Software Engineer at [Checkout.com](https://www.checkout.com).
- 🎓 I graduated from the University of Liverpool with an **MSc in Artificial Intelligence**.
- 💻 I love to write code and learn about new technologies.
- 🌱 I am always open to new ideas and to work together on projects.

## 🎓 My master's thesis: three AI agents walk into a bank 🏦

One looks at the **payment**. One looks at the **customer**. One looks at the **network** around them.
They do not always agree, so I taught them to catch money laundering as a team.

> 🧠 The trick is **MADDPG** (Multi-Agent Deep Deterministic Policy Gradient).
> Each agent has its own **actor** that votes: block or allow. One shared **critic** scores the whole team.
> When a compliance officer corrects a decision, the agents learn from it.

And because agents need a bank to protect, [I built that too](https://github.com/dogaanismail/multi-agents-in-fintech-regulatory-compliance):

```mermaid
flowchart LR
    payment([Payment]) --> engine[Payment engine<br/>event sourcing + sagas]
    engine -- Kafka --> risk[Risk engine]
    risk -- Kafka --> orchestrator{{MADDPG orchestrator}}
    orchestrator <--> pattern[Transaction pattern agent]
    orchestrator <--> customer[Customer risk agent]
    orchestrator <--> network[Network analysis agent]
    orchestrator --> decision([Proceed, escalate or block])
    officer[Compliance officer] -. feedback .-> orchestrator
```

**Built with** Java, Spring Boot, Axon, Kafka, TigerBeetle, Neo4j, Python, PyTorch, XGBoost and React.

### More projects

| Project | What it is |
|---|---|
| [bank-solution](https://github.com/dogaanismail/bank-solution) | A core banking solution with microservices, domain-driven design and event sourcing |
| [read-together](https://github.com/dogaanismail/read-together) | A platform where people who stutter record and share their reading practice |
| [energy-company](https://github.com/dogaanismail/energy-company) | Microservices that let customers monitor energy use, metering points and prices |
| [DevPlatform](https://github.com/dogaanismail/DevPlatform) | A social platform where software developers meet, made with .NET and Angular |

## 🛠️ Tech stack

| Area | Tools |
|---|---|
| **Backend** | Java, Spring Boot, Axon, C#, .NET |
| **Data and events** | Kafka, Avro, PostgreSQL, Neo4j, TigerBeetle |
| **AI** | Python, PyTorch, XGBoost, CatBoost, FastAPI |
| **Frontend** | TypeScript, React |
| **Platform** | Docker, Kubernetes, Terraform, GitHub Actions, OpenTelemetry, Grafana |

## 📊 GitHub activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/activity-dark.svg">
  <img src="assets/activity-light.svg" alt="My GitHub contributions, longest streak and stars" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/languages-dark.svg">
  <img src="assets/languages-light.svg" alt="The languages in my active public repositories" width="100%">
</picture>

<sub>A [GitHub Action](.github/workflows/update-cards.yml) in this repository makes these cards each week. The language card does not include notebooks, HTML or CSS.</sub>

## 🤝 Connect with me

<a href="https://www.linkedin.com/in/ismail-dogan/"><img src="assets/link-linkedin.svg" alt="LinkedIn" height="40"></a>
<a href="https://stackoverflow.com/users/10284940/ismail-dogan"><img src="assets/link-stackoverflow.svg" alt="Stack Overflow" height="40"></a>
<a href="https://ismaildogaan.com"><img src="assets/link-website.svg" alt="ismaildogaan.com" height="40"></a>
