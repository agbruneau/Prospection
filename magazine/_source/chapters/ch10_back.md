# Annexes, statistiques bibliographiques et glossaire consolidé

## 1. Statistiques des références bibliographiques

- **Nombre total de références numérotées :** 288 (`[1]` à `[288]`), arrêtées au **20 décembre 2026**.
- **Prépublications scientifiques arXiv vérifiées via API officielle (`export.arxiv.org`) :** 83 prépublications dédupliquées (Index Annexe A ; 84 entrées citant arXiv dans la bibliographie).
- **Sources réglementaires, législatives, prudentielles et organismes internationaux (estimation par mots-clés) :** ~80 références.
- **Standards ouverts, protocoles et infrastructures de marché (estimation par mots-clés) :** ~52 références.
- **Répartition par millésime de publication :** 2002 : 1, 2013 : 1, 2016 : 1, 2020 : 3, 2022 : 1, 2023 : 4, 2024 : 19, 2025 : 55, 2026 : 201, 2027 : 2

> **Note méthodologique arXiv (texte source) :** Note méthodologique sur les prépublications arXiv : Les métadonnées et prépublications scientifiques issues d'arXiv.org ont été consultées dans le respect des conditions d'utilisation de l'API arXiv (https://info.arxiv.org/help/api/index.html) ; chaque article cité conserve sa licence individuelle d'origine.

---

## 2. Annexe C — Glossaire consolidé (texte intégral et tableaux C.1, C.2, C.3)

# Annexe C Glossaire consolidé des acronymes, protocoles, standards et régulateurs

Cette annexe rassemble de manière unifiée les acronymes techniques, protocoles agentiques, standards sémantiques, progiciels sectoriels et autorités de supervision mobilisés dans l'ensemble des neuf chapitres de la monographie.

**Tableau C.1 : **Protocoles agentiques, architectures d'interopérabilité et standards techniques ouverts

| Acronyme / Terme | Signification complète | Rôle et portée dans la monographie |
| --- | --- | --- |
| **A2A** | *Agent2Agent Protocol* (Linux Foundation / AAIF) | Standard ouvert (v1.0.0, 12 mars 2026 ; intégré à l'AAIF le 27 août 2026) de délégation et collaboration horizontale entre agents opaques via a2a.proto (JSON-RPC 2.0, gRPC, HTTP+JSON) et AgentCard signé JWS [34]. |
| **AAIF** | *Agentic AI Foundation* (Linux Foundation) | Fondation ouverte (décembre 2025) assurant la gouvernance neutre de MCP et d'A2A [33, 34]. |
| **ACL** | *Anti-Corruption Layer* | Couche de traduction et d'isolation événementielle/API protégeant les agents et services modernes des modèles de données patrimoniaux (*mainframe* COBOL/CICS). |
| **ACP** | *Agent Communication Protocol* (ex-IBM BeeAI) | Protocole REST/MIME ouvert en mars 2025, officiellement **fusionné dans A2A le 25 août 2025** et archivé [34, 55]. |
| **AGAC** | *Agentic Access Control* | Modèle de contrôle d'accès orienté **effets** (cinq plans : *grant, plan, delegation, flow, state*) dépassant les permissions statiques d'outils [44]. |
| **Agora** | Méta-protocole Agora (Université d'Oxford) | Méta-protocole adaptatif résolvant le trilemme de communication agentique selon la fréquence des échanges (langage naturel → routines LLM → routines compilées) [54]. |
| **ANP** | *Agent Network Protocol* | Protocole pair-à-pair en trois couches fondé sur les W3C DID (did:web, did:wba) et JSON-LD pour la découverte et la collaboration inter-organisations [74]. |
| **AP2 / TAP** | *Agent Payments Protocol / Visa Trusted Agent Protocol* | Protocoles de paiements agentiques prolongeant A2A/MCP par des mandats cryptographiques vérifiables (AP2) et l'authentification marchande d'agents de confiance (Visa TAP, Mastercard Agent Pay) [73, 133, 134]. |
| **ASP** | *Agent Status Protocol* | Spécification légère (brouillon v0.1, oct. 2026) de signalement d'état multi-axes avec priorité aux superviseurs externes [78]. |
| **AsyncAPI** | *AsyncAPI Specification* (v3.0.0) | Contrat normatif décrivant les interfaces asynchrones et flux d'événements (Kafka, AMQP) [81]. |
| **ATP** | *Agent Telemetry Protocol* | Protocole de télémétrie native agent fondé sur des deltas d'état signés et chaînés, réduisant la surcharge réseau et contextuelle face à OTel JSON [120]. |
| **CaMeL** | *Defeating Prompt Injections by Design* (Google / ETH Zurich) | Architecture isolant le flux de contrôle des données non fiables par un interpréteur sécurisé et un suivi de capacités [111]. |
| **CBCL** | *Common Business Communication Language* | Langage formel de composition protocolaire exigeant des grammaires décidables pour prévenir l'équivocation et les *Weird Machines* [77]. |
| **CloudEvents** | *CNCF CloudEvents Specification* (v1.0) | Enveloppe standardisée de métadonnées d'événements assurant l'interopérabilité sur dorsales EDA hybrides [82]. |
| **CPCT** | *Coût par cas traité* (modèle FinOps agentique) | Indicateur unitaire agrégeant inférence, appels d'outils, orchestration, conformité, supervision humaine et amortissement d'intégration. |
| **DID / VCDM** | *Decentralized Identifiers* (v1.0) / *Verifiable Credentials Data Model* (v2.0) | Recommandations W3C (VCDM v2.0 publiée le 15 mai 2025) permettant l'identité souveraine et les mandats cryptographiques vérifiables inter-organisations [104]. |
| **DPoP / RAR** | *Demonstrating Proof of Possession* / *Rich Authorization Requests* | Extensions OAuth 2.0 liant cryptographiquement les jetons d'accès au détenteur et exprimant des autorisations structurées par tâche [107]. |
| **DSSE / RFC 3161** | *Dead Simple Signing Envelope* / *Time-Stamp Protocol* | Primitives cryptographiques de scellement et d'horodatage probant des capsules d'exécution agentiques [88]. |
| **eBPF / ETW** | *Extended Berkeley Packet Filter* / *Event Tracing for Windows* | Mécanismes noyau utilisés pour corréler les appels MCP aux arbres de processus OS et bloquer les évasions *Living-off-the-Agent* [87]. |
| **EDA** | *Event-Driven Architecture* | Architecture événementielle découplée (Kafka, Flink, CloudEvents, AsyncAPI) servant de système nerveux aux maillages agentiques (*agentic mesh*). |
| **FIPA-ACL** | *Foundation for Intelligent Physical Agents – Agent Communication Language* | Standard historique FIPA (SC00061G, 2002 ; comité IEEE FIPA depuis 2005) définissant des actes de langage formels (*performatives*) et des ontologies pour systèmes multi-agents [75]. |
| **FOCUS** | *FinOps Open Cost and Usage Specification* | Schéma ouvert unifié de facturation infonuagique et IA, relié aux traces OTel dans le modèle à double grand livre [71]. |
| **HITL / HOTL / AITL** | *Human-in-the-Loop / Human-on-the-Loop / Advisor-in-the-Loop* | Modalités de supervision humaine (ou du conseiller inscrit) imposant une validation bloquante avant exécution (HITL/AITL) ou une supervision continue avec coupe-circuit d'arrêt (HOTL) sur les décisions critiques ou fiduciaires. |
| **IR** | *Intermediate Representation* (Représentation intermédiaire) | Programme structuré intermédiaire combinant appels d'agents probabilistes et opérateurs mathématiques déterministes [60]. |
| **MAS** | *Multi-Agent System* (Système multi-agents) | Système composé de plusieurs agents spécialisés coopérant, débattant ou orchestrés de façon hiérarchique ou chorégraphiée [1]. |
| **MCP** | *Model Context Protocol* (Linux Foundation / AAIF) | Standard ouvert client-serveur JSON-RPC 2.0 (2025-03-26 Streamable HTTP + OAuth 2.1 ; 2025-06-18 Resource Server + RFC 8707 ; 2025-11-25 OIDC/CIMD ; 2026-07-28 sans état + ext. tasks SEP-2663) connectant les LLM aux outils et données [33]. |
| **OAuth 2.1 / RFC 8693 / FAPI 2.0** | *OAuth 2.1 Framework, OAuth 2.0 Token Exchange & OpenID Financial-grade API 2.0* | Socle d'autorisation déléguée portant le double contexte sub (humain) et act (agent), complété par RFC 8414, 8707, 9728 et le profil de sécurité bancaire FAPI 2.0 (détenteur contraint DPoP/mTLS) [89, 242]. |
| **OPA / Cedar** | *Open Policy Agent* (CNCF) / *AWS Cedar* | Moteurs déterministes de *Policy-as-Code* évaluant les autorisations hors LLM [112, 113]. |
| **OpenTelemetry GenAI** | *OpenTelemetry Semantic Conventions for Generative AI* (gen_ai.*) | Conventions CNCF (registre Weaver) normalisant les traces distribuées d'agents (gen_ai.agent.*, gen_ai.main_agent.*), d'outils (gen_ai.tool.*), de mémoire (gen_ai.memory.*) et de protocoles MCP/A2A [91]. |
| **OWASP ASI01–ASI10 / MCP-38 / ETDI** | *OWASP Top 10 for Agentic Applications (2026), taxonomie MCP-38 & Enhanced Tool Definition Interface* | Référentiels des dix risques agentiques OWASP [114], des 38 menaces protocolaires MCP [115] et des définitions d'outils signées anti-empoisonnement (ETDI) [238]. |
| **SPIFFE / SPIRE** | *Secure Production Identity Framework for Everyone* (CNCF) | Infrastructure d'attestation délivrant des identités de charge de travail cryptographiques à courte durée de vie (X.509-SVID, JWT-SVID) [90]. |
| **WIMSE** | *Workload Identity in Multi-System Environments* (IETF) | Groupe de travail IETF normalisant la propagation sécurisée d'identités de charges de travail entre domaines hétérogènes [103]. |

*Source : Synthèse consolidée des chapitres 1 à 9 de la monographie *[33, 34, 44, 54, 73, 74, 78, 89–91, 103, 104, 111–114]*.*

**Tableau C.2 : **Standards sémantiques, infrastructures de marché et progiciels sectoriels (Finance, Patrimoine, Assurance)

| Acronyme / Terme | Signification complète | Domaine et portée opérationnelle |
| --- | --- | --- |
| **ACATS** | *Automated Customer Account Transfer Service* (NSCC/DTCC) | Système américain automatisé de transfert de comptes de courtage, référence comparée au couple canadien ATON/Fundserv. |
| **ACORD** | *Association for Cooperative Operations Research and Development* | Organisme mondial de normes d'assurance : P&C XML (v2.15.0), L&A XML (v2.50.00), microservices JSON/REST **NGDS** (v1-14-0) et réassurance **GRLC Gen 2.0** [20, 21]. |
| **APS** | *Attending Physician Statement* | Rapport médical du médecin traitant utilisé en sélection de risques (assurance vie/invalidité) et de plus en plus structuré via HL7 FHIR. |
| **ATON / Fundserv** | *Account Transfer Online Notification* / réseau Fundserv | Infrastructures canadiennes de transfert de comptes de placement et d'ordres de fonds communs, en modernisation sous l'impulsion de l'OCRI [52, 159]. |
| **BIAN** | *Banking Industry Architecture Network* | Architecture bancaire de référence (Service Landscape 14.0, 13 mars 2026) définissant des domaines de services canoniques alignés sur ISO 20022, OpenAPI 3 et AsyncAPI 3 [93]. |
| **BMS** | *Broker Management System* | Progiciel de gestion de cabinet de courtage en assurance de dommages (ex. Applied Epic, Vertafore, Acturis) interfacé aux assureurs via CSIO. |
| **CBPR+ / Lynx / Fedwire** | *Cross-Border Payments and Reporting Plus* / systèmes de paiement de grande valeur | Rails de paiements institutionnels (SWIFT mondial, Lynx au Canada, Fedwire aux É.-U.) ayant migré vers la messagerie structurée ISO 20022 [3, 4, 97]. |
| **CDAnet / ITRANS / CPhAPCS / eClaims (COB)** | Réseaux canadiens de réclamations dentaires, pharmaceutiques et paramédicales | Infrastructures temps réel (ADC, APhC, TELUS Santé) supportant le règlement électronique et la coordination des prestations (Coordination of Benefits — COB, transaction 07 / ligne directrice G4) en assurance collective au Canada [17, 18, 176, 179]. |
| **CSIO** | *Centre d'étude de la pratique d'assurance* (*Centre for Study of Insurance Operations*) | Organisme canadien normalisant les échanges P&C (XML, EDI, INNOTECH JSON/API *Commercial Lines*, eDocs, MPOI) entre assureurs et courtiers [22, 94, 191]. |
| **DCAM** | *Data Management Capability Assessment Model* (EDM Council) | Cadre d'évaluation de maturité de gouvernance des données (v3 lancée mi-2025 avec contrôles IA/infonuagique) [92]. |
| **FDX** | *Financial Data Exchange* | Standard API nord-américain de finance ouverte (v6.4), officiellement désigné le **20 novembre 2026** comme organisme de normes techniques (TSB) au Canada sous la CDBA [6, 7]. |
| **FIBO** | *Financial Industry Business Ontology* (EDM Council / OMG) | Ontologie sémantique OWL/RDF formalisant les concepts juridiques et financiers pour ancrer les graphes de connaissances et agents [92]. |
| **FNOL / STP / LAE** | *First Notice of Loss / Straight-Through Processing / Loss Adjustment Expenses* | Avis initial de sinistre en assurance de dommages, point d'entrée des agents multimodaux visant le règlement sans intervention humaine (STP) des sinistres simples et la compression des frais de gestion de sinistres (LAE), y compris lors d'événements catastrophiques (CAT). |
| **HL7 FHIR / Da Vinci** | *Fast Healthcare Interoperability Resources* (R4 en prod., R5/R6) & guides CDex/PDex | Norme mondiale d'interopérabilité clinique JSON/REST (couplée à SMART-on-FHIR) critique pour l'assurance vie, invalidité et collective [16, 95]. |
| **IARD / P&C / L&A (L&AH)** | *Incendie, Accidents et Risques Divers (Property & Casualty) / Life, Annuity & Health* | Branche de l'assurance de dommages (automobile, habitation, biens et responsabilité des entreprises, responsabilité professionnelle E&O, spécialités), par distinction avec l'assurance de personnes vie, rentes et santé (L&A / L&AH). |
| **ISO 20022** | Norme internationale ISO TC 68 de messagerie financière | Dictionnaire et schéma universel riche pour les paiements, la trésorerie et les valeurs mobilières [96]. |
| **KYC / pKYC / KYB / KYP / AML** | *Know Your Customer (et perpetual KYC), Know Your Business, Know Your Product, Anti-Money Laundering* | Obligations fondamentales de connaissance client/produit, de convenance et de lutte contre le blanchiment d'argent. |
| **LDEx** | *LIMRA Data Exchange* | Standard d'échange de données entre employeurs, plateformes SIRH et assureurs en assurance collective et avantages sociaux [178]. |
| **MGA** | *Managing General Agent* (Agent général gestionnaire) | Intermédiaire délégué détenant un pouvoir de souscription et/ou de règlement de sinistres pour le compte d'assureurs ou de réassureurs. |
| **PMS / OMS** | *Portfolio Management System* / *Order Management System* | Systèmes centraux de gestion de portefeuille et d'exécution d'ordres en gestion de patrimoine et d'actifs. |
| **RTR / FedNow / SEPA Instant** | *Real-Time Rail* (Paiements Canada) / rails instantanés US & UE | Infrastructures nationales/régionales de paiements irrévocables 24/7/365 (RTR désigné système de paiement d'importance le 8 nov. et lancé le 9 nov. 2026) [5, 127, 128]. |
| **Ruschlikon** | Initiative internationale ACORD / Ruschlikon | Programme mondial d'automatisation comptable et sinistres entre courtiers, cédantes et réassureurs adossé aux normes ACORD [196]. |
| **SOV** | *Statement of Values* | État détaillé des valeurs assurées (biens commerciaux/industriels) soumis en souscription commerciale et traité par extraction agentique. |
| **TLH** | *Tax-Loss Harvesting* | Récolte systématique de pertes fiscales pratiquée en *Direct Indexing* et gestion de patrimoine personnalisée [154, 155]. |

*Source : Synthèse consolidée des chapitres 2 à 6 de la monographie.*

**Tableau C.3 : **Autorités de supervision, cadres législatifs, risques et gouvernance (Canada/Québec, UE, É.-U., International)

| Acronyme / Terme | Désignation officielle | Juridiction et portée réglementaire (état vérifié ≤ déc. 2026) |
| --- | --- | --- |
| **3LoD** | *Three Lines of Defense* (Trois lignes de défense) | Modèle de gouvernance des risques séparant unités d'affaires (1re), gestion des risques/conformité/MRM (2e) et audit interne indépendant (3e). |
| **ACCAP / CLHIA** | *Association canadienne des compagnies d'assurances de personnes* | Association sectorielle canadienne vie/santé (157 G$ de prestations versées en 2025, édition 2026 ; ligne directrice G4 sur la coordination des prestations) [15, 18]. |
| **ACVM / CSA** | *Autorités canadiennes en valeurs mobilières* | Organisme faîtier des régulateurs provinciaux des valeurs mobilières (Avis 11-348 sur l'IA ; Avis conjoint 31-368 avec l'OCRI sur la convenance) [45, 164]. |
| **AMF (Québec)** | *Autorité des marchés financiers* (Québec) | Régulateur intégré du secteur financier québécois ; *Ligne directrice sur l'utilisation de l'IA* décision du 30 mars 2026, publiée le 7 avril 2026 (effet 1er mai 2027) [30, 218]. |
| **BAC / IBC** | *Bureau d'assurance du Canada* | Association nationale de l'assurance de dommages publiant avec CatIQ le suivi des pertes catastrophiques assurées [19]. |
| **BRI / BIS** | *Banque des règlements internationaux* | Institution internationale publiant les recherches prudentielles sur l'IA agentique, les paiements et la stabilité financière [227–229]. |
| **BSIF / OSFI** | *Bureau du surintendant des institutions financières* | Régulateur prudentiel fédéral canadien : lignes directrices **E-23** (MRM, effet **1er mai 2027**), **E-21 (résilience opérationnelle), B-13 (cyber) et B-10 (tiers, amendement CDBA du 19 nov. 2026) **[29, 131, 216, 217, 284]**.** |
| **CAI / CPVP** | *Commission d'accès à l'information* (Québec) / *Commissariat à la protection de la vie privée* (Canada) | Autorités de contrôle de la protection des renseignements personnels (Loi 25 au Québec ; LPRPDE/PIPEDA au fédéral) [161, 166, 173, 221]. |
| **CAISI (NIST / ISDE)** | *Center for AI Standards and Innovation* (NIST, É.-U.) / *Institut canadien de la sécurité de l'IA* (ISDE) | Organismes publics dédiés aux normes d'agents IA (*AI Agent Standards Initiative*) et au confinement technique des agents [106, 172]. |
| **CDBA (TSB / OBSI)** | *Consumer-Driven Banking Act* (*Loi sur les services bancaires axés sur les consommateurs*) | Cadre législatif canadien de banque ouverte (sanction C-15 le **26 mars 2026** ; FDX désigné Technical Standards Body — TSB et l'Ombudsman for Banking Services and Investments — OBSI/OSBI désigné organisme externe de traitement des plaintes le 20 nov. 2026 ; comparable au Consumer Data Right — CDR australien [123]) [6, 7]. |
| **CTPP** | *Critical ICT Third-Party Provider* (sous DORA) | Fournisseur tiers critique de TIC soumis à surveillance directe des AES européennes (19 CTPPs désignés en décembre 2026) [150, 223]. |
| **DORA** | *Digital Operational Resilience Act* — Règlement (UE) 2022/2554 | Cadre européen de résilience opérationnelle numérique applicable depuis le **17 janvier 2025** (notification d'incidents RTS 2025/301 et tests d'intrusion fondés sur la menace — Threat-Led Penetration Testing, TLPT, art. 26) [37, 222]. |
| **EBA / EIOPA / ESMA** | Autorités européennes de surveillance (Banque, Assurance, Marchés) | Trio de superviseurs européens encadrant DORA, l'avis EIOPA sur l'IA en assurance et les actions communes ESMA sous MiFID II [150, 170, 174]. |
| **EU AI Act & Omnibus** | Règlement (UE) 2024/1689 amendé par le **Règlement (UE) 2026/1744** (adopté le 8 juil. 2026, en vigueur le 27 juil. 2026) | Cadre européen par niveaux de risque fixant l'application de l'Annexe III (crédit 5b, assurance vie/maladie 5c) au **2 décembre 2027** et Annexe I au 2 août 2028, incluant l'analyse d'impact sur les droits fondamentaux (Fundamental Rights Impact Assessment — FRIA, art. 27) [31, 140]. |
| **FCA** | *Financial Conduct Authority* (Royaume-Uni) | Superviseur britannique pilotant la réforme *Targeted Support* et le programme *AI Live Testing* [132, 135]. |
| **Fed SR 26-2 / OCC 2026-13** | Orientations révisées américaines en gestion du risque de modèle (17 avril 2026) | Cadres remplaçant SR 11-7 aux États-Unis et marquant un recentrage prudentiel distinct du modèle canadien/européen [38, 39]. |
| **FiDA** | *Financial Data Access* (proposition UE retirée) | Proposition européenne d'accès aux données financières inscrite au retrait le **4 novembre 2026** (CWP 2027) [41]. |
| **FINRA / SEC** | *Financial Industry Regulatory Authority* / *Securities and Exchange Commission* (É.-U.) | Régulateurs américains des marchés (Avis FINRA 24-09 et Rapport 2026 sur l'agentique ; retrait SEC PDA S7-12-23 en juin 2025) [167–169]. |
| **FSB** | *Financial Stability Board* (Conseil de stabilité financière) | Organisme international ayant finalisé en octobre 2026 ses *Sound Practices* pour l'adoption responsable de l'IA en finance [124]. |
| **IAIS / NAIC** | *International Association of Insurance Supervisors* / *National Association of Insurance Commissioners* | Instances internationale (Application Paper juil. 2025) et américaine (Model Bulletin IA) de supervision assurantielle [212, 213, 225]. |
| **ICA / CIA** | *Institut canadien des actuaires* | Organisme professionnel canadien encadrant les normes de pratique actuarielle applicables aux modèles d'IA [187]. |
| **ISO/IEC 42001 / 42005** | Normes internationales de système de management de l'IA (AIMS) et d'analyse d'impact | Référentiels certifiables de gouvernance IA (complétés par ISO/IEC 42006) [230, 231]. |
| **Loi 25 / LCCJTI** | *Loi modernisant des dispositions législatives en matière de protection des renseignements personnels* (Québec) | Législation québécoise imposant l'évaluation des facteurs relatifs à la vie privée (EFVP, art. 3.3), la transparence et la révision humaine sur décision exclusivement automatisée (art. 12.1, RLRQ c. P-39.1) et préavis biométrique de 60 jours (LCCJTI art. 44–45) [166, 173]. |
| **LPRPDE / PIPEDA** | *Loi sur la protection des renseignements personnels et les documents électroniques* | Loi fédérale canadienne sur la vie privée (toujours en vigueur après la caducité de C-27 le 6 janv. 2025 ; projet de loi C-36 déposé le 15 juin 2026) [214, 221, 283]. |
| **MRM** | *Model Risk Management* (Gestion du risque de modèle) | Discipline prudentielle encadrant inventaire, validation indépendante, surveillance continue et décommissionnement des modèles et agents. |
| **NIST AI RMF / SP 800-207** | *AI Risk Management Framework* (AI 100-1 / AI 600-1) & Zero Trust Architecture (ZTA) | Cadres normatifs fédéraux américains de gestion des risques IA et d'architecture Zero Trust [105, 232, 233]. |
| **OCRI / CIRO** | *Organisme canadien de réglementation des investissements* | Organisme d'autoréglementation canadien (courtiers en placement et épargne collective ; convenance 31-368, réforme des transferts 4800/4854) [45, 52, 163]. |
| **RGPD (art. 22) / SCHUFA** | *Règlement général sur la protection des données* (UE) et arrêt CJUE C-634/21 | Encadrement européen des décisions individuelles entièrement automatisées et du *scoring* automatisé [141, 142]. |

*Source : Synthèse consolidée des chapitres 1 à 9 de la monographie.*

---

## 3. Synthèse de l'Annexe A — Conformité API arXiv et index des 83 prépublications

Conformément aux exigences méthodologiques et aux conditions d'utilisation de l'API officielle arXiv (https://info.arxiv.org/help/api/index.html), l'ensemble des prépublications scientifiques arXiv citées dans cette monographie a été extrait et vérifié directement contre le service export.arxiv.org selon un débit maîtrisé (au plus une requête toutes les trois secondes), avec attribution complète des auteurs, titres exacts, identifiants et versions. Chaque prépublication demeure soumise à sa licence individuelle d'origine, qui doit être vérifiée sur sa page arXiv avant toute réutilisation du texte intégral.

**Tableau A.1 : **Index exhaustif et dédupliqué des 83 prépublications scientifiques arXiv vérifiées et citées dans la monographie.

*Note : Trois prépublications (*2505.02279v2*, *2507.08065v1*, *2606.19135v1*) ont également été téléchargées en PDF afin de mesurer programmatiquement le gabarit typographique ArXiv (voir Annexe B).*

- **Nombre exact de prépublications indexées dans Tableau A.1 :** 83.
- **Répartition par année (Tableau A.1) :** 2023 : 1, 2024 : 7, 2025 : 19, 2026 : 56
- *(Note : le Tableau A.1 complet de 83 lignes figure dans le rapport DOCX source ; les études clés citées dans le texte sont reprises dans `ch01.md`–`ch09.md` et `key_facts.json`.)*

---

## 4. Synthèse de l'Annexe B — Spécification typographique ArXiv.org (OOXML)

# Annexe B Spécification typographique et transposition OOXML du gabarit ArXiv.org

La mise en page de la présente monographie Word (.docx) transpose de manière programmatique la spécification arxiv_template_spec.json (schéma v1.0.0), établie à partir de l'inspection directe et mesurée de trois prépublications PDF réelles d'ArXiv.org — arXiv:2505.02279v2 (kourgeorge/arxiv-style), arXiv:2507.08065v1 (q-fin.RM, Computer Modern CMR10) et arXiv:2606.19135v1 (cs.MA, Latin Modern) — ainsi que de la feuille de style de référence kourgeorge/arxiv-style (arxiv.sty). La résolution typographique a été auditée sur l'hôte Windows afin de garantir l'absence de toute substitution silencieuse entre Microsoft Word 365 et l'exportation PDF.

**Tableau B.1 : **Correspondance entre les métriques mesurées sur les PDF ArXiv.org et l'ingénierie OOXML de arxiv_docx_engine.py.

| Composant éditorial | Paramètres ArXiv mesurés et appliqués | Implémentation OOXML vérifiée |
| --- | --- | --- |
| Format de page et marges | US Letter (8,5 × 11 po) ; marges 1,0 po G/D/H, 0,95 po B ; zone utile 6,5 po (9 360 twips) | w:pgSz, w:pgMar, different_first_page_header_footer |
| Polices résolues (Windows) | Corps serif Cambria (10,0 pt, interligne 1,15) ; maths Cambria Math ; code Consolas (8,8 pt) | w:rFonts explicite (ascii, hAnsi, cs, eastAsia) |
| Frontispice Page 1 (arxiv.sty) | Ruban supérieur petites capitales ; titre petites capitales 16,5 pt encadré de filets 2,0 pt / 0,75 pt ; tampon vertical marge gauche (sans faux ID arXiv) | Tableau 1×1 w:sz=16 / w:sz=6 ; DrawingML vert270 ancré |
| Résumé et Mots-clés | Titre centré petites capitales 11,5 pt ; paragraphes justifiés indentés 0,50 po G/D (9,5 pt) ; césure automatique fr-CA | w:ind left/right=720, w:autoHyphenation |
| Navigation dynamique | Table des matières (1–3), Liste des tableaux (TC/TOC \f T), Liste des figures (SEQ Figure), pagination PAGE / NUMPAGES | Champs complexes TOC/TC/SEQ/PAGE/NUMPAGES + w:updateFields + mise à jour Word COM |
| Tableaux LaTeX booktabs | Filets horizontaux 1,25 / 0,75 / 1,25 pt ; zéro bordure verticale ; légende au-dessus (keep_with_next) ; note en dessous | w:tblLayout fixed, w:tblHeader, w:cantSplit, w:sz=10/6/10 |
| Équations, encadrés & figures | Équations en tableau 2 colonnes numérotées à droite ; 5 variantes d'encadrés à bordure gauche 2,25 pt ; figures 300 DPI (max 6,3 po) | Indices/exposants natifs w:vertAlign, w:cantSplit, PNG 300 DPI vérifiés |
| Citations & Bibliographie | Citations [N] triées/compactées liées par signet interne ref_N ; bibliographie retrait suspendu 0,42 po (adapté de 0,34 po pour 250+ entrées) ; URLs cliquables et badges de fiabilité | w:hyperlink w:anchor, w:bookmarkStart/End, RT.HYPERLINK |

*Source : *arxiv_template_spec.json *(v1.0.0) et *env_audit.md *(compilation vérifiée via Microsoft Word 365 COM + PyMuPDF).*

---

## 5. Synthèse de l'Annexe D — Journal d'audit et d'ancrage (décembre 2026)

# Annexe D Journal d’audit et d’ancrage (décembre 2026)

La présente annexe consigne le bilan de l’audit intégral de vérification factuelle, bibliographique, réglementaire et linguistique mené le 20 décembre 2026 sur l’ensemble des neuf chapitres, des références bibliographiques et des annexes A à C de la monographie. Chaque fait daté, version protocolaire, texte législatif ou réglementaire, calcul économique (FinOps), identifiant arXiv (interrogé via l’API officielle export.arxiv.org) et hyperlien externe a fait l’objet d’une contre-vérification indépendante à la source primaire. Au total, 337 interventions documentées ont été intégrées (22 critiques, 64 majeures et 251 mineures), ainsi que l’ajout de 35 nouvelles références primaires vérifiées, tout en préservant la démarcation stricte entre l’état vérifié (≤ décembre 2026) et les projections [Prospective 2027–2031].

**Tableau D.1 : **Synthèse quantitative de l’audit et de l’ancrage documentaire par catégorie et sévérité (20 décembre 2026).

| Catégorie d’audit | Critique | Majeur | Mineur | Total |
| --- | --- | --- | --- | --- |
| **Exactitude factuelle et ancrage temporel** | 5 | 27 | 56 | 88 |
| **Références, URLs et correspondance des sources** | 14 | 31 | 86 | 131 |
| **Cohérence transversale et calculs** | 0 | 3 | 43 | 46 |
| **Bonifications sourcées et nuances** | 0 | 2 | 44 | 46 |
| **Français canadien et typographie** | 0 | 1 | 22 | 23 |
| **Structure et lisibilité** | 3 | 0 | 0 | 3 |
| **Total des interventions intégrées** | **22** | **64** | **251** | **337** |

**Synthèse des corrections critiques (22)**

- **[PROTO-028 — P00533] **Les espaces de noms gen_ai.action.* et gen_ai.team.* n'existent pas dans le registre officiel open-telemetry/semantic-conventions-genai ; les espaces normalisés réels sont gen_ai.agent.*, gen_ai.main_agent.*, gen_ai.tool.*, gen_ai.memory.*, mcp.* et a2a.*.

- **[FIN-017 — P00801] **Purge une fuite d'identifiants internes de dossiers de travail (« dossiers de travail internes ») dans la légende source du Tableau 3.2.

- **[FIN-018 — P00803] **Contresens sur Ferenczi et al. (arXiv:2610.27272v1 : « was unable to detect the rounding and precision defects ») et contradiction directe avec le chapitre 2 (P00589, P00592, P00623).

- **[FIN-033 — P00915] **« TRIO » (Transformational Innovation Opportunities : AI, Power and resources, Longevity) est une thématique d'allocation d'actifs du CIO d'UBS recommandée aux clients, et non une plateforme IA opérationnelle déployée chez UBS ; remplacement par les déploiements réels vérifiés d'UBS (STAAT Insights sur Claves, UBS Red sur Azure OpenAI et M365 Copilot).

- **[FIN-046 — P00997] **Purge une fuite d'identifiants internes de dossiers de travail (« dossiers de travail internes ») dans la légende source du Tableau 4.2.

- **[FIN-051 — P01013] **Purge une fuite d'identifiants internes de dossiers de travail (« dossiers de travail internes ») dans la légende source du Tableau 4.3.

- **[ASS-039 — P01190] **Retire l'extrapolation non présente dans le communiqué primaire de Travelers [197] (« 24 h/24 sans temps d'attente » et « pics CAT ») et restitue fidèlement le périmètre officiel documenté (dommages auto, évaluation, bascule humaine à tout moment).

- **[ASS-047 — P01218] **Corrige dans le Tableau 6.2 des déploiements d'assureurs l'attribution erronée de Desjardins (Ajusto, Radar, Omni) à [183], dont l'URL est un communiqué FICO consacré à un concurrent (iA Groupe financier).

- **[ASS-049 — P01237] **Synchronise le Tableau 6.2 avec le communiqué primaire de Travelers [197] en retirant les mentions non étayées « 24/7 » et « pics CAT » (cohérence avec ASS-039).

- **[REF-004 — P01712] **Suppression du fragment d'URL « )insurance-industry. » détaché dans le corps de la référence [20] lors d'une coupure sur parenthèse.

- **[REF-005 — P01712] **Réparation de l'URL [20] tronquée à « (re » (qui renvoyait une page générique ACORD News) vers le communiqué officiel intégral HTTP 200.

- **[REF-010 — P01774] **Correction d'une URL morte HTTP 404 dans [82] (au tag v1.0 le sous-dossier cloudevents/ n'existait pas ; v1.0.2 répond HTTP 200).

- **[REF-011 — P01782] **Correction d'une URL morte HTTP 404 dans [90] vers le répertoire normatif officiel des standards SPIFFE (SPIFFE ID, X.509-SVID, JWT-SVID, Workload API).

- **[REF-015 — P01788] **Correction d'une faute de frappe dans l'URL de [96] (« about-iso-2022 » au lieu du chemin canonique « about-iso-20022 » sur iso20022.org).

- **[REF-021 — P01853] **L'entrée [161] citée en P00996 et P01009 pour l'art. 12.1 de la Loi 25 amalgamait un titre corrompu et un article CSF du 25 août 2021 ne mentionnant ni la Loi 25 ni l'art. 12.1 ; remplacement par la fiche officielle de la CAI encadrant le traitement automatisé sous la Loi 25.

- **[REF-022 — P01853] **Mise à jour de l'URL de [161] vers la source réglementaire primaire de la CAI (HTTP 200) soutenant effectivement les obligations de l'art. 12.1 de la Loi 25 citées en P00996 et P01009.

- **[REF-026 — P01875] **Retrait d'un amalgame non soutenu dans [183] : l'URL primaire FICO documente uniquement iA Groupe financier (80 % d'automatisation) et ne mentionne pas Desjardins (signalé à audit-assurance pour création d'une référence Desjardins dédiée).

- **[REF-027 — P01878] **Retrait d'un amalgame non soutenu dans [186] : l'URL FINEOS ne documente aucunement Sapiens ni SapiensAIP (signalé à audit-assurance avec l'URL primaire sapiens.com pour référencement séparé).

- **[REF-031 — P01888] **Suppression du fragment d'URL corrompu dans le corps de [196] et indication du titre exact et de la version 3.3 (avril 2026) vérifiés dans le PDF officiel.

- **[REF-032 — P01888] **Réparation d'une URL morte HTTP 404 dans [196] (tronquée sur parenthèse « (re ») vers le PDF officiel complet Ruschlikon v3.3 (HTTP 200).

- **[REF2-001 — P01854] **Remplacement en place de [162] (UBS TRIO, thématique boursière retirée de P00918 et P00929 par audit-finance) par la source primaire Microsoft & UBS sur UBS Red (162 → 162), éliminant toute référence orpheline ou erronée.

- **[REF2-002 — P01854] **Mise à jour de l'URL de [162] vers l'étude de cas officielle Microsoft & UBS (HTTP 200) soutenant le déploiement UBS Red (162 → 162).

**Synthèse des principales corrections majeures (64)**

- **[PROTO-001 — P00002] **Accord fautif dans le titre principal ; tout le reste du rapport et la terminologie canadienne officielle (AMF, ACCAP, BAC) emploient « assurance de personnes » et « assurance de dommages ».

- **[PROTO-007 — P00262] **Incohérence interne avec la Section 6.4 (Tableau 6.2, P01203–P01253), qui recense exactement neuf assureurs IARD documentés et non onze.

- **[PROTO-012 — P00344] **Correction de la chronologie normative MCP d'après les changelogs officiels : Streamable HTTP et OAuth 2.1 datent de 2025-03-26, OAuth Resource Server et RFC 8707 de 2025-06-18, et seuls OIDC Discovery, CIMD et URL elicitation datent de 2025-11-25.

- **[PROTO-013 — P00345] **En A2A v1.0 (12 mars 2026), tags[] appartient à AgentSkill et non à la racine d'AgentCard, les états interrompus de TaskState sont INPUT_REQUIRED et AUTH_REQUIRED (interrupted est une catégorie), message/stream est renommé SendStreamingMessage, et le transfert à la LF date du 23 juin 2025 (puis AAIF le 27 août 2026).

- **[PROTO-024 — P00492] **Exactitude mathématique des équations (2.2)–(2.3) : sous réessais aveugles i.i.d., chaque tentative rejetée réexpose au risque d'échec silencieux (1−pᵢ)(1−δᵢ), donnant pᵢ/[1−(1−pᵢ)δᵢ] ; l'équation (2.2) correspond exactement à une réparation ciblée sous invariant vérifié.

- **[PROTO-029 — P00535] **Précision probatoire conforme à la révision v2 d'arXiv:2609.12582v2, qui retire le résultat de rejeu de v1 et quantifie explicitement 0/30 sur agents écrivant des fichiers et 0/270 en direct.

- **[FIN-002 — P00678] **Le 27 août 2026, FRFS a effectivement reprogrammé la version Fedwire Funds supprimant les adresses non structurées à novembre 2027, mais SWIFT a retiré cette obligation de SR 2026 sans fixer d'interdiction ferme en novembre 2027, ouvrant plutôt une consultation sur des seuils gradués.

- **[FIN-003 — P00682] **La réf. [5] ne couvre que la désignation PCSA du 8 nov. 2026 ; selon les pages officielles de lancement de Paiements Canada, le T3 2027 vise le plein volume des participants des phases initiales, tandis que l'accessibilité à plus de 9 Canadiens sur 10 porte sur la première année suivant le lancement (d'ici nov. 2027).

- **[FIN-005 — P00686] **Comble l'absence du statut réglementaire américain dans le texte de la section 3.1.3 (« convergence nord-américaine ») et documente la ligne États-Unis du Tableau 3.1 (P00704).

- **[FIN-009 — P00727] **La réf. [7] correspond à FDX Canada et non à BIAN ; remplacement par [93] et le communiqué officiel BIAN Service Landscape 14.0 [93].

- **[FIN-011 — P00727] **Corrige l'attribution erronée à [7] (FDX Canada) au profit de [93] (groupes AI Readiness / AI Usage) et du document officiel Q&A du webinaire BIAN Agentic Banking Studio / Schema Studio [260] confirmant Graph RAG et la cartographie COBOL/API.

- **[FIN-024 — P00850] **L'URL de [154] est le communiqué Cerulli de déc. 2022 sur le Direct Indexing (800 G$) et ne traite pas de l'IA ; [262] pointe vers l'étude officielle Cerulli du 9 sept. 2026 sur l'adoption de l'IA en gestion de patrimoine.

- **[FIN-034 — P00917] **Ancre la ligne UBS du Tableau 4.1 sur les métriques opérationnelles vérifiées dans Evident AI [137] et l'étude de cas officielle Microsoft/UBS [162].

- **[FIN-035 — P00918] **Remplace [162] (note thématique d'investissement boursier TRIO, hors sujet pour un déploiement opérationnel) par l'étude de cas primaire Microsoft/UBS sur UBS Red [162].

- **[FIN-036 — P00923] **L'URL de [137] ne couvre que l'indice Evident AI des banques (sans mention de Vanguard) ; [265] pointe vers le rapport officiel Evident AI Index for Asset Management 2026 (17 nov. 2026) attestant la 2e place de Vanguard derrière BlackRock.

- **[FIN-047 — P01005] **Harmonise la frise 2027 du Tableau 4.3 avec les jalons officiels vérifiés de Paiements Canada (P00682), de FRFS/SWIFT (P00678) et du CDR australien (P00687).

- **[ASS-005 — P01027] **Distingue le standard cœur (FHIR R5 / scrutins R6) des guides Da Vinci CDex v2.1.0 et PDex v2.2.0, qui reposent officiellement sur FHIR R4 (v4.0.1) à fin 2026.

- **[ASS-006 — P01030] **TELUS Santé eClaims couvre 25 professions admissibles en 2026 (et non 16), après l'ajout en juin 2026 des Behaviour Analysts et Marriage & Family Therapists.

- **[ASS-010 — P01055] **Corrige dans le Tableau 5.1 la version FHIR sous-jacente aux guides Da Vinci CDex v2.1.0 et PDex v2.2.0 (FHIR R4 v4.0.1 en 2026, et non R5/R6).

- **[ASS-011 — P01059] **Synchronise le Tableau 5.1 avec les 25 professions couvertes par TELUS Santé eClaims en 2026 (cohérence avec ASS-006).

- **[ASS-015 — P01084] **Rattache l'article 12.1 de la RLRQ, c. P-39.1 (Loi 25) à son texte officiel LégisQuébec, [173] ne pointant que vers la LCCJTI (c. C-1.1, conservée à la phrase suivante).

- **[ASS-017 — P01090] **Remplace [183] (communiqué FICO sur iA Groupe financier) par la source primaire Desjardins Assurance collective [270] pour Omni, et harmonise l'accord grammatical.

- **[ASS-019 — P01097] **Découple SapiensAIP/MCP de [186] (page d'événement FINEOS 2024) en l'ancrant sur le communiqué officiel Sapiens d'octobre 2026 documentant SapiensAIP, Sapiens Brain et MCP.

- **[ASS-020 — P01115] **Corrige dans le Tableau 5.2 l'attribution erronée de Desjardins Omni à [183] (FICO / iA Groupe financier).

- **[ASS-026 — P01145] **Corrige l'indicateur de The Geneva Association [23] (les deux tiers déclarent un rendement positif tandis que > 80 % constatent un gain de productivité, et non 67 %) et ajoute les repères coûts/risques vérifiés (80 % coûts de jetons, 93 % cyber/confidentialité).

*Les 39 autres interventions de ce niveau sont consignées exhaustivement dans le journal complet d’audit accompagnant la monographie.*
