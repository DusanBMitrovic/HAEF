---
title: "HAEF: Heterogeneity-Aware Evaluation of Blockchain Interoperability for IoT Systems"
---

::: {custom-style="Authors"}
[First Name Last Name]^1,\*^ and [First Name Last Name]^2^
:::

::: {custom-style="Affil"}
^1^[Department, Institution, City, Postal Code, Country]
:::

::: {custom-style="Affil"}
^2^[Department, Institution, City, Postal Code, Country]
:::

::: {custom-style="Affil"}
\*Corresponding Author: [First Name Last Name]. Email: [email address]
:::

::: {custom-style="Affil"}
Received: XX Month 202X; Accepted: XX Month 202X
:::

::: {custom-style="AbstractCMC"}
**Abstract:** IoT systems increasingly connect edge gateways, permissioned (consortium) ledgers and public blockchains. The security of the whole system therefore depends on the mechanism that carries verified events from one ledger to another. Cross-chain bridges are among the most frequently attacked components: in the eight incidents analysed in this paper (2021–2023), assets with a nominal value of about USD 2.6 billion were stolen. Existing taxonomies compare interoperability solutions with fixed criteria. They do not say how the differences between a specific source and destination network change what is feasible, which evidence is required, and how measured performance should be read. We propose HAEF (Heterogeneity-Aware Evaluation Framework). HAEF describes each network with a typed profile in six dimensions, activates versioned dependency rules, and checks seven feasibility conditions (G0–G6) in three-valued logic. These conditions cannot be compensated by good scores on other criteria. One of them (G0) explicitly checks the provenance of IoT data at the gateway. We prove three properties of the framework (non-compensation, monotonicity in evidence, and a sound upper bound on the minimum compromise coalition) and release an open, executable implementation. The validation has two parts. First, on eight real incidents (Ronin, Harmony Horizon, Multichain, Wormhole, Nomad, BNB Token Hub, Poly Network, Qubit), a fixed-criteria baseline accepted seven of eight configurations. HAEF rated none of them as feasible. It rejected two using only information that was public before the attack, and for the other six it returned "undetermined" together with an evidence obligation that targets the actual root cause. Second, on a local testbed with two EVM chains, k-of-n attestation and Ed25519 device signatures, we measured safe end-to-end latency (p50 from 1.05 s to 7.01 s, depending on the confirmation policy), verification cost (55.8–124.0 thousand gas for k = 1–10) and behaviour under source-chain reorganisation. The configuration that a latency-only ranking would pick accepted 10/10 events that were later removed by a reorg. HAEF excluded that configuration in advance for scenarios with irreversible actions.
:::

::: {custom-style="AbstractCMC"}
**Keywords:** blockchain interoperability; Internet of Things; cross-chain bridges; network heterogeneity; security evaluation; finality; data provenance; three-valued logic.
:::

::: {custom-style="NomenTitle"}
Nomenclature
:::

| Abbreviation | Meaning | Abbreviation | Meaning |
|---|---|---|---|
| BFT | Byzantine Fault Tolerance | IoT | Internet of Things |
| CCIP | Cross-Chain Interoperability Protocol | MPC | Multi-Party Computation |
| CCV | Cross-Chain Verifier (CCIP) | PoW | Proof of Work |
| DVN | Decentralized Verifier Network | XCM | Cross-Consensus Message format |
| EVM | Ethereum Virtual Machine | L~safe~ | Safe end-to-end latency |
| HAEF | Heterogeneity-Aware Evaluation Framework | G0–G6 | HAEF feasibility conditions |
| IBC | Inter-Blockchain Communication | R0–R10 | HAEF dependency rules |


# 1 Introduction

## 1.1 Context and Motivation

Blockchain applications rarely run in isolation. Smart contracts allow IoT processes to be automated between parties that do not trust each other [1,2]. In a typical IoT system, sensors send readings and an edge gateway checks and aggregates events [3,4]. A consortium platform manages permissions, while a public blockchain provides external verifiability or settlement [5]. No single ledger can meet all requirements for privacy [6], governance, throughput and multi-organisation access at the same time. Real systems therefore connect several ledgers that differ in technical and organisational terms. Interoperability lets an event that was verified on one network cause an effect on another. Many mechanisms exist for this [7,8]. However, each of them adds new security and operational dependencies [9,10]. The same holds for multi-chain architectures in general [11].

These dependencies are not abstract. Between 2021 and 2023, cross-chain bridges suffered a series of attacks with losses of hundreds of millions of USD per incident [12,13]. These attacks have been analysed in detail [14,15], and similar patterns appear in attacks on DeFi protocols [16]. The root causes vary: stolen keys of a small number of operators (Ronin, Harmony), centralised control of MPC keys (Multichain), flaws in signature or proof verification (Wormhole, BNB Token Hub), a bug introduced by an upgrade (Nomad), privileged functions reachable through cross-chain messages (Poly Network), and wrong interpretation of events (Qubit) [13,14]. In all cases, security could not be inferred from the name or the type of the solution. It depended on the concrete configuration: who holds the keys, which check is actually executed, who can change the rules, and what exactly the destination accepts.

Blockchain networks differ in access control, validator selection, consensus, finality, execution environment and governance. A verifier built for one kind of consensus proof cannot always be reused on another network. A message that is safe after deterministic finality needs different rules on a network where reorganisations (reorgs) are possible. A link across a consortium boundary adds authorisation and privacy requirements [17,18]. IoT adds a chain of data provenance. Resource-constrained devices cannot run full nodes [19,20]. The system must therefore separate three questions: is the sensor reading authentic [21], is the ledger entry authentic, and is the transfer to the other network correct?

## 1.2 Problem Statement

We do not ask "which interoperability protocol is the best". We ask: for a given pair of networks and the requirements of an IoT application, which configurations are feasible, which evidence is needed for that decision, and when are measured performance figures comparable? Existing approaches have three weaknesses. First, differences between networks are mostly described as context and are not used as an input to the evaluation. Second, qualitative comparisons mix the properties of a mechanism with the properties of a specific implementation and its security configuration. Third, weighted sums hide constraints that cannot be compensated: a solution that does not authenticate source events does not become acceptable because it is cheap or fast.

## 1.3 Research Questions

RQ1: Which differences between blockchain networks are decisive for evaluating interoperability in blockchain–IoT systems?

RQ2: How do these differences affect security, trust, performance and implementation complexity?

RQ3: How can these differences be built into a transparent, repeatable and executable evaluation procedure with proven properties?

RQ4: Does such a procedure recognise configurations that led to real incidents better than a fixed-criteria evaluation?

RQ5: How do the confirmation (finality) policy and the attestation threshold change safe latency, cost and resilience in actual operation?

## 1.4 Contributions

The paper makes five contributions:

1. **Heterogeneity model and rule catalogue.** A six-dimensional network profile, a directed difference profile for a pair of networks, and a versioned rule catalogue (R0–R10). The rules turn differences into concrete evidence obligations and measurement protocols.
2. **Non-compensatory feasibility check with formal properties.** Seven conditions G0–G6 in three-valued (Kleene) logic, including condition G0 for IoT data provenance at the gateway, and three proven propositions: non-compensation, monotonicity in evidence, and a sound upper bound on the minimum compromise coalition.
3. **Open executable implementation.** A reference implementation of HAEF with JSON profiles, rules and property-based tests.
4. **Retrospective validation on eight real incidents.** A systematic comparison with a fixed-criteria baseline, with separate "before the incident" and "after the incident" views.
5. **Experimental testbed for blockchain–IoT interoperability.** We measure safe latency broken down into components t0–t5, verification cost as a function of the threshold, and behaviour under source-chain reorgs, attestor failures and increasing load. We also run a battery of negative tests against the verifier.

## 1.5 Paper Organisation

Section 2 reviews related work. Section 3 describes the research method. Section 4 formalises the heterogeneity dimensions. Section 5 defines HAEF and its properties, and Section 6 its implementation. Sections 7 and 8 present the retrospective and experimental validation. Section 9 discusses the results, implications and threats to validity. Section 10 concludes the paper.

# 2 Background and Related Work

## 2.1 Interoperability and Responsibility for Security

In this paper, interoperability means that a source system can deliver an event, message, instruction or state change to a destination system, so that the destination can apply a clear acceptance rule. This definition deliberately separates three layers: transport, verification and application logic. A relayer can deliver data without proving that it is valid. A cryptographic proof shows that data was written to a ledger, but not that a sensor measured the correct value [22]. A smart contract can also mishandle a perfectly valid message [8].

This separation has a theoretical basis. Correct communication between two distributed ledgers reduces to the fair exchange problem, so it cannot be achieved without some trust assumption [8]. Every interoperability solution therefore introduces trust somewhere: in the consensus of the source network, in a committee of signers, in economic collateral, or in an intermediary. The question is not whether trust exists, but where it sits and how concentrated it is.

Whether a blockchain is needed at all depends on whether several mutually distrusting parties write a shared state and whether a trusted third party could do that job instead [6]. The same question applies to a link between two networks. A bridge that depends on one operator brings back the trusted third party that the blockchain was meant to remove.

## 2.2 Mechanisms for Connecting Blockchain Networks

Early mechanisms targeted asset exchange without intermediaries. Atomic swaps use hash time-locked contracts. An exchange among several parties is modelled as a directed graph, and the protocol guarantees that a party that follows the rules cannot end up worse off [23]. This approach does not carry arbitrary messages, and all parties must stay online during the exchange. Cross-chain interoperability can also be built from ordinary transactions on each chain [24]. XCLAIM introduces cryptocurrency-backed assets. Vaults lock collateral, and dishonest behaviour is punished by seizing that collateral [25].

Sidechains were proposed to move assets between a main chain and a secondary chain through a two-way peg [26]. For proof-of-stake chains, sidechain transfers can be certified with ad-hoc threshold multisignatures produced by the stakeholders of the sending chain [27]. A review of sidechain technologies compares the main designs and their trade-offs [28].

The second approach is the light client, or relay. The destination stores headers of the source network and checks inclusion proofs of events. IBC follows this design. It offers reliable, ordered and authenticated communication between modules on different ledgers. The protocol separates a transport layer (transport, authentication and ordering) from the application layer [29]. Channels can be ordered or unordered, and packets carry timeouts and acknowledgements [30]. IBC v2 simplifies these layers and supports more client verification models [31]. In Cosmos, the time needed to relay IBC messages has been measured and analysed in practice [32].

The main drawback of a light client is the cost of verifying the source consensus on the destination. ETH Relay lowers this cost by accepting block headers optimistically and allowing them to be disputed [33]. zkBridge takes another route: a zk-SNARK proof that a block header is valid is produced off-chain, and the destination only checks a short proof. This removes trust in a committee and reduces verification cost [34].

The third approach uses external verifiers: notary schemes, committees, multisig and MPC. A set of signers watches the source network and signs events. Threshold ECDSA lets n parties jointly produce one standard ECDSA signature without any party knowing the full private key [35]. BLS signatures are very short [36], which makes them convenient for committee attestations. The security of this approach depends on who holds the keys, not on the cryptography. This difference is central to the incidents in Section 7.

The fourth approach is shared security. Chains that share one validator set can exchange messages inside the same trust domain. Polkadot XCM is a message format, not a transport protocol. Messages travel over XCMP, HRMP or vertical message passing between the relay chain and the parachains [37]. HRMP stores messages on the relay chain, so it is more expensive than the planned XCMP [38].

When all these mechanisms are called "bridges", the differences between message format, transport, verification of source state and application protocol are lost [29]. The same problem appears in ledger-to-ledger communication in general [8]. A verifiable intermediate representation has been proposed to make different cross-chain protocols interoperable with each other [39].

## 2.3 Taxonomies and Evaluation Criteria

Interoperability solutions are usually grouped into three classes. Public connectors include sidechains and relays, notary schemes and hash time-locks. Blockchains of blockchains include platforms such as Polkadot and Cosmos. Hybrid connectors include trusted relays, blockchain-agnostic protocols and blockchain migrators [7]. A later systematic survey reviews interoperability mechanisms, their properties and their applications [40]. Cross-chain technology has also been analysed as a way to build bridges between otherwise isolated distributed ledgers [41]. These classifications are useful for a market overview, but they do not say what must be checked for a concrete pair of networks.

A second line of work proposes evaluation criteria. One survey of interoperability technologies groups criteria into security, privacy, performance and functionality [9]. A feature-based classification describes solutions through a set of characteristics and lists open challenges [18]. Communication between heterogeneous blockchains has been reviewed separately [17]. A 2025 survey compares cross-chain solutions at several architectural levels [42]. Existing crosschain communication protocols have been compared in a dedicated survey [10]. Multi-chain architectures can be classified by topology and trust model [11].

Security and privacy have received focused attention. A systematisation of knowledge on the security and privacy of blockchain interoperability covers both bridge designs and real attacks [43]. A multivocal review, which combines academic and grey literature, collects the main security and privacy challenges in this area [44]. For permissioned networks, a systematic review covers the security and privacy of interoperability [45].

Computers, Materials & Continua has published several solutions to specific problems. Cross-chain transactions can be protected with fully homomorphic encryption (FHE), so that intermediaries process data they cannot see [46]. A post-quantum authentication scheme between trust domains has been built on a multi-chain architecture [47]. A cross-blockchain consensus mechanism lets one blockchain govern another [48]. Blockchain has also been used to trace data across domains [49]. These works solve individual problems, but they do not give a procedure for choosing and checking a whole configuration.

All the works above apply the same criteria to every pair of networks. They do not explain how a difference in finality, access control or governance changes which criterion is mandatory and which is only desirable. HAEF fills this gap.

## 2.4 Bridge Attacks and Smart Contract Security

A separate body of work analyses attacks on cross-chain bridges. Bridge attacks from 2021 and 2022 can be classified by attack vector, and stolen keys and flawed signature checks are among those vectors [14]. Attacks from 2023 show that similar classes of flaws keep recurring [50]. Attack surfaces, existing defences and open problems of bridges have been systematised in a dedicated study [13]. Flaws in the architectural design of bridges can be mapped to concrete mitigations [12]. A recent survey reviews bridge security challenges, defensive solutions and future directions [51]. The Xscope tool detects bridge attacks by checking security properties over real transactions [15].

Bridges are ultimately smart contracts, so general findings on contract security also apply. Vulnerabilities of Ethereum contracts can be grouped into the Solidity level, the EVM level and the blockchain level [52]. Symbolic execution showed that flaws such as transaction-ordering dependence, timestamp dependence and mishandled exceptions are common in deployed contracts [53]. Front-running bots and miner extractable value (MEV) can threaten consensus stability, not only individual users [54]. Attacks on DeFi protocols can be classified in layers: network, consensus, smart contract, protocol and auxiliary services [16].

Two conclusions follow. First, incident root causes cluster around four themes: verification, key control, upgrades and message semantics. Second, cryptographic verification alone cannot prevent flaws in contract logic. None of these works, however, gives a procedure that tells an evaluator which evidence to collect before deciding on a specific pair of networks and a specific scenario. HAEF provides exactly this step.

## 2.5 Blockchain and IoT

Smart contracts allow IoT processes to be automated and services to be shared between parties that do not trust each other [1]. The integration of blockchain and IoT faces known challenges: limited storage, scalability, security, anonymity and the legal framework [2]. Blockchain applications in IoT span many domains, and each has its own open problems [3]. Resource-constrained devices usually cannot store the whole chain or take part in consensus [4]. A 2025 review systematises the applications, opportunities and challenges of this integration [5].

The Blockchain of Things (BCoT) architecture shows how a blockchain fits between the device layer and the application layer [19]. A systematic survey groups integration efforts by application domain (smart home, smart city, supply chain) and by maturity [20]. IoT security can be analysed per layer, with blockchain as one possible solution [55].

Several access control architectures exist. In one, IoT devices are not part of the blockchain, and a single smart contract manages access rights through management hubs [56]. Another scheme grants access based on device reputation attributes [57]. Ether-IoT uses a lightweight cache algorithm to make access control work in real time [58]. Federated learning has been combined with blockchain for scalable access control [59]. For a smart home, a lightweight blockchain with a local miner and without proof-of-work has been proposed [60].

Cross-chain mechanisms have also been designed specifically for IoT. Multiple blockchains can be integrated through a cross-chain solution for IoT data management [61]. A cross-chain network has been implemented to raise the performance of IoT blockchain applications [62]. Identity-based encryption (IBE) has been used to secure cross-chain communication in IoT [63]. An anonymous but supervisable cross-chain protocol protects privacy in zero-trust IoT applications [64]. In industrial IoT, cross-chain storage and access control have been combined to manage device data [65]. A cross-chain reputation scheme supports a shared charging platform [66]. An architecture for cross-chain interoperability in next-generation blockchain systems has been presented for IoT settings [67].

Cross-domain authentication is a related problem. A master-slave chain structure supports trusted authentication of devices across IoT domains [68]. A split-chain design makes such authentication more efficient [69]. A post-quantum scheme protects cross-domain authentication in IoT against quantum adversaries [70]. Similar schemes exist for smart parks [71] and for industrial IoT without certificates [72].

These IoT-specific works show that the need is real, but each of them proposes and evaluates one mechanism. None gives a way to compare mechanisms for a given pair of networks, and none links the provenance of IoT data to the choice of interoperability mechanism.

NIST defines six baseline security capabilities of IoT devices: device identification, device configuration, data protection, logical access to interfaces, software update and cybersecurity state awareness [21]. Companion guidance explains how organisations set requirements for IoT devices [73]. These capabilities are a good starting point for controls on the device and gateway side. IoT adds two extra boundaries: between the physical process and the digital measurement, and between the device network and the blockchain infrastructure. Cryptographic integrity of a cross-network transfer should therefore not be confused with the provenance and accuracy of the measurement itself. HAEF captures this through condition G0.

## 2.6 Finality

Finality is the point after which an event can no longer be reverted, and it differs across consensus families. Casper FFG adds a finality layer on top of block production: a block is finalised when validators holding two thirds of the stake vote for it, and validators who violate the rules can be identified and penalised [74]. GRANDPA separates block production from finality and can finalise a whole chain of blocks in one round [75]. Ebb-and-flow protocols provide two ledgers at once: one that stays available under network partitions and a finalised prefix that stays safe [76]. A case study of the Binance consensus examines whether blocks that a finality gadget marks as final are in fact final [77]. For a bridge, these results mean that "final" is a property of a specific consensus implementation, not a generic label. HAEF therefore treats finality as a typed attribute of the source network.

## 2.7 Representative Industrial Architectures

LayerZero is a messaging protocol in which each application chooses its own verification configuration [78]. LayerZero v2 uses configurable Decentralized Verifier Networks (DVNs). The actual verification policy depends on the application path, the required and optional DVNs, and the confirmation rules [79].

Chainlink CCIP 2.0 combines off-chain verification with on-chain rule enforcement, with optional additional cross-chain verifiers (CCVs) [80]. Responsibility for security is shared between the operators and the application [81]. Version 2.0 introduces configurable finality policies [82]. The waiting time for finality depends on the source network [83].

These families (IBC, XCM, LayerZero and CCIP) were chosen because they differ. They show that one has to compare concrete configurations, not product names.

## 2.8 Positioning of This Work

Table 1 summarises what representative prior work covers and what HAEF adds.

Table 1: Coverage of representative prior work and of HAEF. IoT: the work targets IoT explicitly. Incidents: the work analyses real bridge incidents. Eval.: the work defines a procedure for evaluating a concrete configuration.

| Ref. | Type | Main focus | IoT | Incidents | Eval. | What HAEF adds |
|-----|------|-----------|---|-----|----|-----------|
| [7] | Survey | Taxonomy of interoperability solutions | – | – | – | Pair-specific profiles and feasibility conditions |
| [40] | Survey | Systematic survey of interoperability | – | – | – | Scenario-dependent evidence obligations |
| [8] | SoK | Cross-ledger communication, trust limits | – | – | – | Link from network differences to required evidence |
| [9] | Survey | Criteria: security, privacy, performance, functions | – | – | Partly | Criteria activated by the scenario |
| [17], [18] | Survey | Heterogeneous ledgers, feature classification | – | – | Partly | Executable feasibility procedure |
| [43], [44] | SoK, review | Security and privacy of interoperability | – | Yes | – | Formal non-compensatory decision rule |
| [12], [13] | SoK | Bridge design flaws, attack surfaces | – | Yes | – | Evidence obligations tied to root causes |
| [14], [50] | SoK | Reviews of bridge hacks 2021–2023 | – | Yes | – | Retrospective validation against a baseline |
| [51] | Survey | Bridge security solutions and outlook | – | Yes | – | Testbed measurements under equal guarantees |
| [15] | Tool | Detection of bridge attacks | – | Yes | – | Pre-deployment evaluation, not detection |
| [34], [33] | System | zk and optimistic light clients | – | – | – | Comparison of verification models by evidence |
| [26], [27] | System | Sidechains and two-way pegs | – | – | – | Coalition bound for threshold certificates |
| [61], [62] | System | Cross-chain IoT data management | Yes | – | – | Mechanism-independent comparison |
| [63], [64] | Scheme | Secure and private cross-chain IoT messaging | Yes | – | – | Provenance condition G0 at the gateway |
| [68], [69] | Scheme | Cross-domain IoT authentication | Yes | – | – | Link between identity and bridge verification |
| [19], [20] | Survey | Blockchain–IoT integration | Yes | – | – | Interoperability as part of the evidence chain |
| [74], [76] | Protocol | Finality gadgets and ledgers | – | – | – | Finality policy derived from the loss model |
| This work | Framework | Evaluation method with implementation and validation | Yes | Yes | Yes | Proven properties, baseline comparison, measurements |

# 3 Research Method

## 3.1 Approach

The work follows design science research [84,85], in a form suited for publication in this field [86]: we build an artefact for a clearly defined evaluation problem and then evaluate the artefact. The evaluation has three parts, in line with the FEDS framework for evaluation in design science research [87]: (i) a formal analysis of the properties of the decision logic (Section 5.6), also checked with automated tests; (ii) a retrospective validation on real incidents, with a comparison against a baseline (Section 7); and (iii) controlled experiments on a local testbed (Section 8). In addition, the framework is illustrated on four protocol families and three IoT scenarios (Sections 5 and 7.5).

The unit of analysis is one concrete, directed interoperability path: the mechanism and its version, the route, the verifier configuration, the transport, the pair of networks and the application conditions. Protocol documentation was analysed as of October 2026.

## 3.2 Sources of Evidence

For claims about architecture, we use sources in the following order of priority: a formal specification or official documentation confirmed by source code; peer-reviewed technical papers; public architecture documents and post-mortem analyses; third-party commentary. Vendor documentation is authoritative for how a system is meant to work, but it does not prove security or performance on its own. Each piece of evidence is tied to a version, a route and a configuration date. The literature was collected with targeted searches in Crossref and OpenAlex (terms "blockchain interoperability", "heterogeneous blockchain", "cross-chain evaluation", "cross-chain bridge attack", "light client", "relay", "sidechain", "finality gadget", "DVN", "CCIP architecture", "cross-chain IoT", "blockchain IoT"), complemented by backward snowballing from the included surveys. The review is targeted and is not a systematic review in the sense of the PRISMA 2020 guidelines [88].

## 3.3 Selection of Incidents for the Retrospective Validation

Incidents were selected with criteria defined in advance: (a) an attack on a mechanism that transfers messages or assets between networks, between 2021 and 2023; (b) a public root-cause analysis exists (a project post-mortem or an independent technical analysis); (c) a nominal loss of at least USD 50 million; (d) the root cause lies in verification, key control, an upgrade or message semantics, not in an end-user mistake. Eight incidents meet these criteria (Table 6).

# 4 Heterogeneity Dimensions of Blockchain Networks

## 4.1 Network Profile and Difference Profile

A blockchain network N at time τ is described by the profile

$P(N,\tau) = (p_1, p_2, p_3, p_4, p_5, p_6;\ v, \tau)$EQTAB(1)

where p~1~ denotes access and membership rules, p~2~ consensus and validator organisation, p~3~ finality and proof of accepted state, p~4~ governance and upgrade authority, p~5~ network and security architecture, p~6~ execution and data representation, and v the implementation version. The values describe a concrete implementation, not a property attributed to the name of an ecosystem.

For a source network A and a destination network B we define the directed difference profile

$H(A,B) = (d_1, d_2, d_3, d_4, d_5, d_6)$EQTAB(2)

where each d~i~ is a set of typed predicates rather than a number (e.g., {source finality = probabilistic, destination finality = deterministic, irreversible action at destination = yes}). The relation is directed: a proof from A may be verifiable in B while the reverse is not. Keeping the original facts avoids the false assumption that a difference in access model can be compared numerically with a difference in finality.

Table 2: Heterogeneity dimensions and their consequences for evaluation.

| ID | Dimension | Recorded properties | Question for the pair | Affects |
|---|---|---|---|---|
| H1 | Access and permissions | Public/private reads, validator eligibility, transaction admission, identity | Can destination participants obtain and check the permitted source evidence? | Feasibility, privacy, trust |
| H2 | Consensus | Validator selection, fault assumptions, protocol family | Does the supported verification method authenticate source attestations? | Security assumptions, proof cost |
| H3 | Finality | Settlement proof, reorg model, confirmation policy | When can a source event be treated as final? | Latency, reversal risk |
| H4 | Governance | Upgrades, emergency controls, administrators | Who can change verification rules or pause the link? | Operational risk, concentration of control |
| H5 | Network and security architecture | Shared or independent security, layers, bridges | Where are messages authenticated and who can fail? | Trust model, failure isolation |
| H6 | Execution and data | Virtual machine, encodings, proof APIs, contract interfaces | Can a verified message be interpreted and executed correctly? | Compatibility, mapping, gas |

## 4.2 Access and Permissions (H1)

This dimension determines who can take part in consensus, read state, submit transactions and obtain the data needed for proofs. A permissioned network may publish block headers while hiding their content, or allow only certain identities to send messages over a bridge. The evaluation therefore treats visibility of evidence and the right to submit transactions separately. Hyperledger Fabric is a good example: it has structured identity and membership control, but it does not automatically export proofs that anyone could check on another network [89]. When networks differ in H1, we check whether external relayers may read event attestations, whether destination verifiers can check consortium signatures, and whether confidential content must stay off-chain.

## 4.3 Consensus (H2)

This dimension covers the validator configuration, membership changes, voting rules and the form of proof that another network can check. BFT consensus tolerates fewer than one third of Byzantine participants and gives deterministic finality [90,91]. Modern BFT protocols such as HotStuff reduce communication to linear complexity [92]. Longest-chain consensus gives only probabilistic settlement [93,94]. The deeper a block lies in the chain, the lower the probability that it will be reverted [95]. In a fully asynchronous model, deterministic consensus is impossible even with one faulty process [96], so timing and participant assumptions must be stated explicitly. The destination does not need to run the same algorithm. It must, however, have a reliable way to confirm the relevant source state, either directly [30] or through a network of attestors [8,22]. The evaluation checks whether a supported verifier exists, which assumptions it adds, whether it tracks validator-set changes, and whether its cost is acceptable at the destination. When the source is confirmed by attestation, the key quantity is not the number of signers but the smallest coalition of organisations that reaches the threshold if compromised (Section 5.6).

## 4.4 Finality (H3)

Finality determines when, and under which assumptions, an event can no longer be reverted. Deterministic finality, probabilistic settlement and configurable confirmation policies give different moments at which a message may safely trigger an irreversible effect in another system [22,30]. Finality gadgets add a separate finality layer, so the same chain can expose both a fast head and a slower finalised head [74,75]. Some platforms therefore define a separate finality waiting time for each network [81,83]. The relation is directed and depends on the application: a displayed alert can be corrected later, while an automatic payout or a physical actuation cannot. We decompose end-to-end latency as

$L_{safe} = (t_1 - t_0) + (t_2 - t_1) + (t_3 - t_2) + (t_5 - t_3)$EQTAB(3)

where t~0~ is the moment the device signs the reading, t~1~ the inclusion of the event in a source block, t~2~ the moment the source reaches the confirmation threshold required by the scenario, t~3~ the moment the required attestations are collected, and t~5~ the moment the destination application accepts the message. t~5~ is counted only for events that satisfy condition G4. In this way L~safe~ compares candidates under the same security guarantee.

## 4.5 Governance and Upgrades (H4)

The source chain can change its consensus rules, serialisation format or contract behaviour. The bridge itself may have separate upgrade keys and emergency pause mechanisms. H4 is therefore relevant even when the connection is feasible at the start. The evaluator records who may change security-critical parameters, whether a timelock exists, how the system is tested after an upgrade, and whether privileged functions are reachable through entry points that accept cross-chain messages. The Nomad and Poly Network incidents (Section 7) show that exactly these items decide the outcome.

## 4.6 Network Architecture and Security Domains (H5)

Two parachains in a shared security environment are very different from two independent chains connected by an external verifier set. In the first case, part of the assumptions comes from shared components. In the second case, source consensus, off-chain attestation and destination execution are separate failure domains [8,37]. This applies to DVN-based systems and to CCIP as well [79,80]. The number of independent failure domains, who actually holds control, overlap between validator sets, and reliance on the same software implementation are different risks. They cannot be reduced to one number.

## 4.7 Execution and Data Representation (H6)

Even a valid proof does not guarantee that the destination contract interprets the message correctly. H6 covers execution environments, encoding and address formats, event schemas, call semantics and error handling [29,31]. CCIP, for example, has its own message format and execution rules [80]. For IoT, timestamps, sensor IDs, units of measurement, provenance hashes and sequence numbers must be added. A wrong mapping breaks integrity even when cryptographic verification succeeds. This happened in the Qubit incident, where a deposit event was emitted although no asset was actually transferred [13].

## 4.8 Dependencies Between Dimensions

The dimensions are not independent. The consensus implementation determines which finality proofs exist. Governance can change membership and verification rules. Permissions limit the availability of proofs. Execution costs influence the choice of verification method. A sum of six differences would suggest a numerical meaning that does not exist. HAEF therefore uses categories and evidence-linked dependency rules.

# 5 The HAEF Framework

## 5.1 Unit of Analysis and Output

HAEF is a methodological artefact and a decision-support tool, not a new interoperability protocol. It checks whether a given configuration meets the requirements of a specific application. When evidence is available, it compares feasible configurations without hiding the differences between the connected ledgers. An evaluation case is

$X = (A, B, M, S, E, t)$EQTAB(4)

where A and B are the source and destination networks (with versions), M is the interoperability configuration (version, source and destination contract or module, route, transport, verification policy, intermediaries, gateway and control authorities), S is the IoT scenario with its acceptable risk limits, E is the versioned evidence set, and t is the evaluation date. The paths A→B and B→A are evaluated separately.

For a case X, HAEF returns

$Y(X) = (F, Q, U, T)$EQTAB(5)

where F is a three-valued feasibility outcome (feasible, infeasible, undetermined), Q is a set of per-criterion scores with units, conditions and evidence, U is a set of assumptions and unknowns, and T is a trace that links each finding to a rule, a version and a piece of evidence. A family-level claim ("LayerZero supports cross-chain messaging") does not by itself show that a specific route exists or that it is secure.

![Figure 1: Inputs and outputs of HAEF.](figures/fig1_io.png){width="5.95in"}

## 5.2 Typed Representation of Heterogeneity

For each dimension the evaluator records four things: (i) the observable properties of networks A and B; (ii) the resulting technical mismatch; (iii) the part of configuration M that resolves the mismatch; and (iv) the evidence needed to confirm that it is resolved. A difference matters only if it triggers a constraint or an obligation in scenario S or configuration M. Different consensus algorithms do not imply incompatibility if a verifier in B can confirm the finalised state of A. Conversely, the same virtual machine does not solve the trust problem if the route depends on one privileged signer without any controls [8,12]. The same holds for permissioned networks [45].

![Figure 2: Research and evaluation flow in HAEF.](figures/fig2_flow.png){width="4.0in"}

## 5.3 Evaluation Criteria and Measurement Protocols

HAEF separates mandatory properties, which cannot be compensated, from engineering criteria that are suitable for comparison. Table 3 defines ten criteria and the minimum measurement protocol for each. Criteria are activated according to the scenario. A mandatory property is first checked as a feasibility condition and only then described as a characteristic of the solution. Each evidence record has the form e = (case_id, criterion_id, claim, source_type, locator, source_version, retrieval_date, test_context, observation, unit, uncertainty, reviewer). A value without evidence is marked "undetermined", never zero or an average.

Table 3: HAEF evaluation criteria and evidence requirements.

| ID | Construct and indicator | Evidence and comparability rules |
|---|---|---|
| C1 | Authenticity of the source event: verifier type, correct domain, rejection of invalid proofs | Verifier specification and code, negative tests (invalid proof, forged signature, wrong domain, replay) [8,12] |
| C2 | Residual trust: minimum compromise coalition of organisations, upgrade privileges | List of operators, keys and organisations; the number of signers alone does not measure decentralisation [12,13] |
| C3 | Replay, ordering and failures: unique IDs, idempotence, timeouts | Tests for duplicates, reordering and failed execution [30,79] |
| C4 | Access and confidentiality: published fields and metadata, identity exposure | Field-level disclosure map; a prohibition is not compensated by throughput [21,45] |
| C5 | Safe latency L~safe~: p50, p95, p99 from t~0~ to t~5~ | Timestamped traces, source finality policy; compare only under equal guarantees [29,83] |
| C6 | Throughput and scaling: accepted messages/s under controlled load | Predefined load profiles, number of routes, resource measurements |
| C7 | Reliability and recovery: delivery ratio, stuck messages, recovery time | Full message life cycle; undelivered messages stay in the denominator |
| C8 | Implementation and operation effort: adapters, codecs, off-chain roles | Repeatable specification of components and integration steps |
| C9 | Semantic compatibility: unambiguous decoding and execution in B | Payload schema and negative tests (e.g., event without asset transfer) [37,89] |
| C10 | Total cost per accepted event: gas, service fees, infrastructure | Gas measured at the same load and date; failed messages are not omitted |

![Figure 3: Network heterogeneity and scenario constraints determine which evidence checks are relevant.](figures/fig3_rules.png){width="5.5in"}

## 5.4 Dependency Rules Between Heterogeneity and Criteria

The central artefact is a versioned rule catalogue R. A rule r = (precondition, condition or criterion, required evidence, consequence, origin, status) expresses a justified link between a difference in the networks and an evaluation obligation. The precondition refers to typed properties of A, B, M and S. The consequence sets the value of a feasibility condition (T, F or ?) and, when the value is not T, states what must be proven. Each rule is labelled by origin: (a) defined by protocol semantics, (b) supported by a published analysis, or (c) an analytical hypothesis for future validation. Compared with the initial catalogue, we added rules R0 (IoT data provenance), R2b (minimum coalition), R2c (negative verifier tests), R4b (privileged functions reachable through messages) and R10 (re-evaluation after an upgrade). Table 4 shows the catalogue.

Table 4: HAEF rule catalogue (version 1.0).

| Rule | Precondition | Condition | Required evidence and consequence |
|---|---|---|---|
| R0 (IoT) | Scenario requires provenance of device data | G0 | Device signature check at the gateway and an identity registry; forwarding unsigned readings gives F [21] |
| R1 (H1) | Scenario forbids publishing certain fields | G3 | Map of published fields; a forbidden field in the payload gives F, a missing map gives ? [45,89] |
| R2 (H2/H5) | Destination has no supported verifier for source consensus | G2 | Client implemented for the pair A→B; confirmed absence gives F [8,29] |
| R2b (H5) | Verification by attestation (multisig, MPC, committee, gateway) | G2 | List of operators and organisations; a minimum coalition below the required one gives F [12,13] |
| R2c (H2) | Any verification | G2 | Negative tests pass (invalid proof, forged signature, wrong domain, replay); a failed test gives F, reliance on a deprecated API gives ? [13,97] |
| R3 (H3) | Source without deterministic finality, irreversible action in B | G4 | Confirmation depth d and reorg bound b; d ≤ b gives F [29,83] |
| R4 (H4) | Verification logic is upgradeable | G6 | Admin coalition and timelock; a small coalition without a delay gives F [12] |
| R4b (H4/H5) | Entry point executes arbitrary cross-chain calls | G6 | Access control analysis; if a message can change the verifier, F [14] |
| R6 (H6) | Source schema differs from destination interface | G5 | Codec version and semantic negative tests; confirmed incompatibility gives F [30,31] |
| R7 (H5/H6) | Multi-hop route or partial support | G1 | Actual map of directed routes; one successful link does not prove coverage [79,80] |
| R10 (H4) | Verification logic changed after the last evaluation | G2 | New configuration M′ and repeated negative tests; without them ? [98] |

The rules do not claim universal causal effects. For example, R3 does not say that probabilistic finality is always slower. It says that acceptable latency depends on when an event is considered final. Section 8.5 shows this dependency experimentally.

## 5.5 Three-Valued Feasibility Check

Each alternative is checked against seven non-compensatory conditions: G0 IoT data provenance (active when the scenario requires it); G1 a supported directed route exists; G2 B can authenticate the source event in an acceptable way; G3 access and privacy rules are respected; G4 finality and reversal behaviour are acceptable; G5 the destination interprets the message correctly and executes only authorised actions; G6 governance and emergency mechanisms are acceptable. Each condition takes a value from {T, F, ?}, where ? means that evidence is missing or not convincing enough. When several rules affect the same condition, the value is computed by Kleene conjunction (F ≺ ? ≺ T, the minimum is taken). The overall outcome is

$F(X) = \text{infeasible if } \exists i: G_i = F;\ \text{feasible if } \forall i: G_i = T;\ \text{undetermined otherwise}$EQTAB(6)

Table 5: HAEF feasibility conditions and evidence obligations.

| Condition | Acceptance question | Minimum evidence for T; typical case for F or ? |
|---|---|---|
| G0 Provenance | Does the gateway accept only readings signed by registered devices? | Signature check and identity registry; unsigned readings give F |
| G1 Route | Is a route A→B configured for this message type? | Both endpoints implemented; marketing material only gives ? |
| G2 Verification | Does B authenticate the event from A under an acceptable threat model? | Verifier, minimum coalition ≥ required, negative tests pass; a small coalition or a failed test gives F |
| G3 Policy | Does the route respect access and confidentiality constraints? | Map of published fields; forbidden identifying content gives F |
| G4 Finality | Is the source acceptance rule safe for the intended effect? | Confirmation depth above the reorg bound; d ≤ b with an irreversible action gives F |
| G5 Semantics | Can B execute the event safely and idempotently? | Versioned schema and semantic tests; proven incompatibility gives F |
| G6 Control | Do upgrades and emergency measures meet governance requirements? | Admin coalition, timelock, privileges not reachable through messages; otherwise F |

A failed condition can be resolved by changing the architecture. Such a change is recorded as a new configuration M′, not as a correction of M. For example, attestation through a trusted gateway can make G2 satisfiable, but it adds a new point of trust that must be included in C2. The difference between "infeasible" and "undetermined" matters. The absence of a public IBC client for a consortium ledger does not prove that one cannot be built. A confirmed acceptance of an invalid proof, however, does prove that the configuration is infeasible.

![Figure 4: Mandatory feasibility checks come before the comparison of alternatives.](figures/fig4_gate.png){width="5.5in"}

## 5.6 Formal Properties

Let g = (G~0~, …, G~6~) ∈ {T, F, ?}^7^ be the condition vector and F(g) the outcome according to Eq. (6). We say that g′ is a *completion* of g if g′~i~ = g~i~ for every g~i~ ≠ ?. In other words, new evidence only replaces ? values.

**Proposition 1 (Non-compensation).** *If G~i~ = F for some i, then F(g) = infeasible, regardless of the other conditions and of any score in Q.*

*Proof.* This follows directly from Eq. (6). Q is filled only for feasible cases (Algorithm 1, step 8), so no weighted aggregation can change the outcome. □

**Proposition 2 (Monotonicity in evidence).** *If g′ is a completion of g, then (i) F(g) = infeasible implies F(g′) = infeasible, and (ii) F(g) = feasible implies F(g′) = feasible.*

*Proof.* (i) A condition with value F is not changed by a completion. (ii) A feasible vector has no ? values, so g′ = g. □ As a consequence, new evidence never overturns a final decision already made for the same configuration. Changing the outcome requires a change of configuration (M → M′) or of scenario, and this change is recorded.

**Proposition 3 (Upper bound on the minimum coalition).** *Consider a set of operators with key counts per organisation, where the organisation of some operators is unknown. If each unknown operator is treated as a separate organisation, the greedy selection of organisations with the most keys yields a value ĉ that is (a) the exact minimum when all organisations are known, and (b) an upper bound on the true minimum coalition c\* for any assignment of unknown operators to organisations. Hence the conclusion G~2~ = F for ĉ < c~min~ is safe even with incomplete data.*

*Proof.* (a) For a fixed number j of organisations, the largest key total is obtained by the j organisations with the largest individual totals. The smallest j that reaches the threshold is therefore the greedy choice. (b) Merging operators into the same organisation does not decrease the largest key total reachable with j organisations. The threshold therefore cannot require more organisations than when all unknown operators are kept apart. □

The propositions were also checked with automated property-based tests in the spirit of QuickCheck [99], using the Hypothesis library [100]: properties 1 and 2 on all generated condition vectors, property 3(b) on 300 randomly generated operator sets with random organisation assignments, and property 3(a) by exhaustive comparison with the optimum on all instances with four operators and up to three keys per operator (Section 6).

## 5.7 Conditional Comparison of Feasible Alternatives

Only alternatives with F = feasible enter the comparison of performance or cost. For criterion C~j~ we record q~j~(X) = (value, unit, measurement protocol, uncertainty, evidence). Without weights we use a partial order: M~a~ conditionally dominates M~b~ in scenario S if both are feasible, the compared criteria were measured with compatible protocols, M~a~ is not worse on any relevant criterion, and it is better on at least one, taking uncertainty into account. A weighted aggregation U(M|S) = Σ~j~ w~j~(S)·u~j~(q~j~) can be used only when real preferences have been elicited and trade-offs checked [101,102]. By Proposition 1, it can never override G0–G6.

## 5.8 Evaluation Procedure

Algorithm 1: HAEF evaluation for a defined IoT scenario.

```
INPUT: networks A and B; scenario S; candidates M[1..k];
       evidence registry E; rule catalogue R.
1. Fix the network versions, governance parameters and date.
2. For each Mi identify the directed route, components, participants.
3. Build P(A), P(B) and H(A,B), keeping categorical and
   asymmetric differences.
4. Activate the applicable rules from R; record a condition
   value and an obligation for each.
5. Compute G0..G6 by Kleene conjunction of the values per condition.
6. If some condition is F: Mi is infeasible; record cause and M'.
7. Else, if some condition is ?: Mi is undetermined;
   list the missing evidence.
8. Else: Mi is feasible; measure the applicable criteria (Q).
9. Compare feasible alternatives by conditional dominance (5.7).
10. Repeat steps 3-9 when a network version, verifier or
    scenario changes.
OUTPUT: Y(Mi) = (F, Q, U, T) for each alternative.
```

The complexity of one evaluation is O(|R| + n log n), where n is the number of verification operators (sorting in Proposition 3). For a system of m ledgers, the full directed topology has m(m−1) routes, and each route is evaluated separately.

# 6 Reference Implementation

HAEF is implemented in Python as a library without external dependencies (module `haef/engine.py`). A case X is given in JSON with the fields A, B, M and S. Rules are registered functions with an ID and a title. The output Y(X) contains the outcome, the condition values, the activated rules, the unknowns and a trace (rule, reason, obligation) for each finding. The same module contains the fixed-criteria baseline used in Section 7. The property-based tests from Section 5.6 are written with pytest and Hypothesis [100], and all of them pass. The code, input cases, experiment scripts and raw results are available in a public repository [REPOSITORY: TO BE FILLED IN, URL and archive DOI, e.g., Zenodo]. Reproducing all analyses and experiments on a standard computer takes about 10 minutes.

# 7 Validation I: Retrospective Analysis of Cross-Chain Bridge Incidents

## 7.1 Protocol

The goal of the retrospective validation is to answer RQ4: when HAEF is applied to configurations that led to real incidents, does it refuse to declare them feasible, and do its evidence obligations target the actual root cause? For each of the eight incidents (Table 6) we coded two views of case X. The *before view* contains only information that was public before the incident (e.g., a multisig threshold visible in the contract, a public contract upgrade, a public deprecation notice for an API). All other values are unknown, and HAEF reads them as ?. The *after view* adds facts from post-mortem analyses. All incidents were evaluated in the same scenario S~bridge~: the action at the destination is irreversible (minting or unlocking assets), compromising verification must require at least three independent organisations, changing the verifier must require at least two, and upgrades must have a timelock of at least 24 hours.

The baseline (B) represents a fixed-criteria evaluation at the level of the solution family, without pair profiles, evidence obligations or a three-valued outcome. A candidate is acceptable if (b1) the family declares support for both chains and (b2) the verification is a light client, optimistic or shared security, or it has at least five declared signers, or a declared decentralised node network. This threshold reflects common checklists based on verification type and validator count. For each incident, the HAEF condition that corresponds to the root cause was fixed before the evaluation was run (column "Root-cause condition" in Table 6). The case coding, the baseline and the scripts are part of the public repository.

Table 6: Incidents included in the retrospective validation.

| Incident | Date | Loss (USD m) | Verification | Established root cause | Root-cause condition | Sources |
|-----|-----|----|-----|-------------|-----|----|
| Poly Network | 2021-08-10 | ≈ 611 | Committee (keepers) | The manager contract could change the keeper keys through an arbitrary cross-chain message | G6 | [13,14] |
| Qubit QBridge | 2022-01-27 | ≈ 80 | Relayers | A deposit with a zero token address emitted an event without any asset transfer | G5 | [13] |
| Wormhole | 2022-02-02 | ≈ 320 | 13 of 19 guardians | Signature verification did not check that the supplied account was the real system account (deprecated API) | G2 | [14,97] |
| Ronin | 2022-03-23 | ≈ 624 | Multisig 5 of 9 | Four keys of one organisation and one key of another were enough to reach the threshold | G2 | [13,103] |
| Harmony Horizon | 2022-06-23 | ≈ 100 | Multisig 2 of 5 | Two keys held by the same team were compromised | G2 | [104] |
| Nomad | 2022-08-01 | ≈ 190 | Optimistic | An upgrade on 2022-06-21 set the trusted root to 0x00, so unproven messages were accepted | G2 | [13,98] |
| BNB Token Hub | 2022-10-06 | ≈ 566 | Light client (IAVL proofs) | IAVL proof verification did not reject nodes with a right child, so a forged proof was accepted | G2 | [13,105] |
| Multichain | 2023-07-07 | ≈ 126 | MPC | All MPC nodes ran on servers controlled by one person | G2 | [13,106] |

## 7.2 Results

Table 7 shows the outcomes. The baseline accepted seven of eight configurations. Only Qubit was not accepted, and only because the number of relayers was not declared, not because of the root cause of the attack. In the before view, HAEF rated none of the configurations as feasible. Two (Ronin and Harmony) were rejected as infeasible using only information available before the attack: the minimum compromise coalition was two and one organisation, respectively, while the scenario requires at least three (rule R2b, Proposition 3). The remaining six received the outcome "undetermined". In all eight cases, the condition linked to the root cause had the value F or ?. The evidence obligation that HAEF set for that condition targets the established root cause directly: the identity of the MPC node operators (Multichain), a forged-signature negative test and replacement of the deprecated API (Wormhole), repeated negative tests after the verifier upgrade (Nomad, R10), an invalid-proof negative test (BNB), an analysis of whether privileged functions are reachable through messages (Poly Network, R4b), and a semantic test for an event without asset transfer (Qubit). In the after view, when the established facts are added, all eight configurations become infeasible, and each through its root-cause condition. This shows that the rule catalogue can express all analysed classes of root cause.

Table 7: Outcomes of the baseline and of HAEF (before and after views).

| Incident | Baseline | HAEF before: outcome | HAEF before: root-cause condition and obligation | HAEF after |
|-----|-----|-----|------------|------|
| Poly Network | accepts | undetermined | G6 = ?; check whether privileged functions are reachable through messages (R4b) | infeasible (G6 = F) |
| Qubit | rejects (relayer count unknown) | undetermined | G5 = ?; semantic test "event without transfer" (R6) | infeasible (G5 = F) |
| Wormhole | accepts | undetermined | G2 = ?; deprecated API and forged-signature negative test (R2c) | infeasible (G2 = F) |
| Ronin | accepts | **infeasible** | G2 = F; minimum coalition 2 < 3 (R2b) | infeasible (G2 = F) |
| Harmony Horizon | accepts | **infeasible** | G2 = F; minimum coalition 1 < 3 (R2b) | infeasible (G2 = F) |
| Nomad | accepts | undetermined | G2 = ?; verifier changed without repeated negative tests (R10) | infeasible (G2 = F) |
| BNB Token Hub | accepts | undetermined | G2 = ?; invalid-proof negative test (R2c) | infeasible (G2 = F) |
| Multichain | accepts | undetermined | G2 = ?; identities of the MPC node operators (R2b) | infeasible (G2 = F) |
| **Total** | **7/8 accepted** | **0/8 feasible; 2/8 infeasible** | **8/8 root-cause condition ≠ T; obligation targets the cause** | **8/8 infeasible** |

## 7.3 Interpretation

The results show a difference in the kind of decision, not a better ability to predict attacks. The baseline gives a yes/no rating from the declared properties of the family. "Nine validators" or "light client" therefore pass, regardless of who holds the keys and whether invalid proofs are really rejected. HAEF does not claim that it would have found the bug in the Wormhole or BNB Token Hub code. It only refuses to declare the configuration feasible until there is evidence that tests for such a bug. For Ronin and Harmony, HAEF gives a stronger conclusion, because Proposition 3 guarantees that F is correct even when the organisations of some operators are unknown. The outcome "undetermined" is therefore useful in practice: it turns the general question "is the bridge secure?" into a concrete list of evidence that the decision-maker must obtain.

That HAEF can also accept a configuration when the evidence is complete is shown in Section 8.6, on testbed configurations where all evidence is available.

## 7.4 Limitations of the Retrospective Analysis

Coding the before view depends on judging what was publicly known before each incident. For Ronin we assume that the distribution of validator keys across organisations could be determined from the public validator set, and for Harmony that it was known that the signers belonged to the same team. If this was not the case, the outcome would be "undetermined" instead of "infeasible", but the conclusion that no configuration is feasible would stay the same. The mapping of root causes to conditions and the coding of cases were done by one researcher, which carries a risk of hindsight bias. The sample of eight incidents has no control group of bridges without incidents, so false-alarm rates cannot be estimated. The study with independent raters described in Section 9.5 addresses these limitations.

## 7.5 Documentation-Based Application to Protocol Families and IoT Scenarios

Besides the incidents, we applied HAEF to the documented properties of four families (IBC, XCM with its transports, LayerZero v2, CCIP 2.0) in three hypothetical IoT scenarios. In S1 (industrial evidence logging), a gateway writes a cryptographic commitment of an event to a permissioned ledger A, and an external auditor needs a proof that can be checked on a public ledger B without disclosing personal or business data. In S2 (cross-ledger verification of IoT alerts), a device alert recorded on A triggers an operational procedure on B, and A and B have different finality semantics. S2a assumes an irreversible physical actuation, and S2b a revocable alert. In S3 (multi-ledger coordination), several organisational networks use gateways to produce signed digests for several destination ledgers.

Table 8: Dominant heterogeneity, mandatory conditions and outcome of the documentation-based application per scenario.

| Scenario | Dominant heterogeneity | Mandatory conditions | Outcome for the four families from public documentation |
|-----|----|----|-----------|
| S1: gateway → private ledger → public auditor | H1, H2/H5, H6 | G0, G2, G3, G5 | Undetermined for all families: a client or supported route for the private ledger and a map of published fields are missing; XCM without a separate bridge is out of scope |
| S2: device alert → source confirmation → destination procedure | H2, H3, H5 | G0, G2, G4, G5 | Undetermined until a concrete finality policy is specified (e.g., full or earlier finality in CCIP, DVN confirmations in LayerZero); examined experimentally in Section 8 |
| S3: several gateways and ledgers | H4, H5, H6 | G1, G5, G6 | Undetermined until each directed route is confirmed; m ledgers give m(m−1) routes that are checked separately |

Vendor documentation confirms how a mechanism is designed, but not that an active route exists for a hypothetical pair of networks. The outcome "undetermined" is therefore expected here. The application still shows two things. First, the same family can be conditionally applicable in one scenario and out of scope in another (XCM in S1 and S2). Second, changing only the privacy rule (S1) or only the loss model (S2a → S2b) changes the set of mandatory conditions, not the name of the recommended protocol.

# 8 Validation II: Experimental Testbed

## 8.1 Testbed Architecture

The testbed implements scenario S2 (and parts of S1) as an attested route: device → gateway → network A → k-of-n attestors → network B. The device signs each reading with an Ed25519 key [107,108]. The gateway checks the signature against a device identity registry (condition G0). It then writes only the hash of the device ID, the sequence number and the hash of the reading to the `SourceRegistry` contract on network A (condition G3: the raw reading, the ID and the location are not published). The attestors watch events on A, wait for d confirmations and sign a message in the ERC-191 signed-data format [109]. The message contains a domain tag, the source chain ID, the source contract address, the destination chain ID, the receiver address, the event sequence number and the payload. A relayer submits k signatures to the `Receiver` contract on network B. The contract verifies the signatures (ecrecover with protection against malleable signatures), requires a strictly increasing signer order (no duplicates), the threshold k, and one-time use of each sequence number. The contracts are not upgradeable (G6). As a control case we use `ReceiverNaive`, a variant without domain separation and without rejection of repeated signatures from the same attestor. This corresponds to the class of flaw reported for Celer in 2023 [50].

Table 9: Testbed configuration.

| Item | Value |
|---|---|
| Networks | Two local EVM chains (Foundry anvil 1.5.1), IDs 1001 (A) and 1002 (B); block time 1.0 s (A) and 1.3 s (B), deliberately different so that block phases are not synchronised |
| Contracts | Solidity 0.8.28, optimiser with 200 runs, EVM version Cancun |
| Client software | Python 3.13, web3.py 8.0.0, eth-account 0.14.0, PyNaCl 1.6.2 |
| Attestation | n = 5 attestors, k = 3 (except in E2), secp256k1 signatures |
| Hardware | Virtual machine with 4 x86-64 cores; all processes on the same host |
| Timing | Monotonic clock (perf_counter), chain state polled every 20 ms |

## 8.2 E1: Safe Latency and Its Components

For d ∈ {0, 1, 3, 6} confirmations we generated 60 events each, at 2 events/s. Table 10 and Figure 5 show that L~safe~ grows linearly with d (approximately d × the block time of network A). The other components (inclusion on A, attestation and acceptance on B) stay stable. Attestation (three signatures) takes about 13 ms and is not visible in the figure. When candidate latencies are compared, it is therefore decisive at which confirmation depth they are measured. The difference between d = 0 and d = 6 is about 6 s, an order of magnitude more than all other components together.

Table 10: Safe latency L~safe~ (s) and component medians, 60 events per configuration.

| d | L~safe~ p50 | L~safe~ p95 | L~safe~ p99 | t~1~−t~0~ (p50) | t~2~−t~1~ (p50) | t~3~−t~2~ (p50) | t~5~−t~3~ (p50) | Delivered |
|---|---|---|---|---|---|---|---|---|
| 0 | 1.05 | 1.77 | 1.86 | 0.30 | 0.01 | 0.013 | 0.69 | 60/60 |
| 1 | 2.06 | 2.76 | 2.86 | 0.30 | 1.01 | 0.013 | 0.68 | 60/60 |
| 3 | 4.01 | 4.77 | 4.87 | 0.31 | 3.01 | 0.013 | 0.67 | 60/60 |
| 6 | 7.01 | 7.76 | 7.86 | 0.31 | 6.02 | 0.013 | 0.68 | 60/60 |

![Figure 5: Components of safe latency for different confirmation depths d (component medians; p50 and p95 of L~safe~ above the bars).](figures/fig5_latency.png){width="6.0in"}

## 8.3 E2: Verification Cost as a Function of the Threshold

We measured the gas used by `accept()` for k ∈ {1, 2, 3, 5, 7, 10} (n = k + 2, five messages each). The cost grows linearly, from 55.8 thousand (k = 1) to 124.0 thousand gas (k = 10). This is about 7.6 thousand gas and 65 bytes of calldata per additional signature (Figure 6). The result quantifies the trade-off behind rule R2b: a higher threshold, and thus a larger minimum coalition, has a predictable and moderate cost at the destination. This cost, however, is paid for every event. For high-volume IoT telemetry, this is an argument for batching events into digests.

![Figure 6: Gas used by accept() on network B as a function of the threshold k.](figures/fig6_gas.png){width="4.6in"}

## 8.4 E3: Negative Tests of the Verifier

Rules R2c and R6 require evidence that the receiver rejects invalid messages. Table 11 shows the results of the negative test battery. `Receiver` passes all seven tests. `ReceiverNaive` accepts three copies of one attestor's signature as three votes and accepts signatures meant for another receiver instance (wrong domain). HAEF therefore gives G2 = F for this configuration, even though the other tests pass.

Table 11: Negative tests of the receiver (✓ = expected behaviour).

| Test | Receiver | ReceiverNaive |
|---|---|---|
| Valid k-of-n signatures are accepted | ✓ | ✓ |
| Fewer than k signatures are rejected | ✓ | ✓ |
| Signatures from unauthorised keys are rejected | ✓ | ✓ |
| A repeated signature from the same attestor is rejected | ✓ | ✗ (accepted) |
| Signatures for another domain (receiver or chain) are rejected | ✓ | ✗ (accepted) |
| A modified payload with the original signatures is rejected | ✓ | ✓ |
| Replay of an already accepted message is rejected | ✓ | ✓ |

## 8.5 E4: Source-Chain Reorganisation

Network A was run in manual mining mode. In each of 10 trials per value of d, an event was included in a block, the attestors observed the chain head with 0, 1 and 2 confirmations, and then a reorg removed the block that contained the event (revert to a snapshot taken before the event). This corresponds to a reorg bound of b = 2 confirmations. We measured how many orphan events were accepted: events that B accepted but that no longer exist on A after the reorg.

Table 12: Acceptance of events removed by a reorg (b = 2, 10 trials per value of d).

| Confirmation depth d | 0 | 1 | 2 | 3 | 4 | 6 |
|---|---|---|---|---|---|---|
| Accepted orphans | 10/10 | 10/10 | 10/10 | 0/10 | 0/10 | 0/10 |
| Outcome of rule R3 for S2a | G4 = F | G4 = F | G4 = F | G4 = T | G4 = T | G4 = T |

The results match rule R3 exactly (d ≤ b gives F). The experiment is deterministic by construction. Its value is that it shows, on real contracts, signatures and transactions, that the consequence of a wrong confirmation depth is not probabilistic but total: every message with too few confirmations that is hit by a reorg causes an effect at the destination for an event that no longer exists.

## 8.6 HAEF Applied to the Testbed Configurations

The results of E1–E4 were entered as evidence into HAEF cases for S2a (irreversible action) and S2b (revocable alert). We assumed that the five attestors belong to five different organisations. Table 13 shows the outcomes.

Table 13: HAEF outcomes for the testbed configurations.

| Configuration | S2a: outcome | S2b: outcome | L~safe~ p50 / p95 (s) | Gas per event on B |
|---|---|---|---|---|
| d = 0 | infeasible (G4 = F) | feasible | 1.05 / 1.77 | 70,956 |
| d = 1 | infeasible (G4 = F) | feasible | 2.06 / 2.76 | 70,956 |
| d = 2 | infeasible (G4 = F) | feasible | not measured in E1 | – |
| d = 3 | **feasible** | feasible | 4.01 / 4.77 | 70,956 |
| d = 6 | feasible | feasible | 7.01 / 7.76 | 70,956 |
| d = 3, all five attestors in one organisation | infeasible (G2 = F) | infeasible (G2 = F) | – | – |
| d = 3, ReceiverNaive | infeasible (G2 = F) | infeasible (G2 = F) | – | – |

The table shows three results. First, HAEF declares a configuration feasible when the evidence is complete. The "undetermined" outcomes in Section 7 are therefore not caused by a framework that never accepts anything. Second, a latency-only ranking would choose d = 0 (p50 1.05 s), and exactly this configuration accepted 10/10 events removed by a reorg in E4. In S2a, HAEF excludes d ≤ 2, and among the feasible candidates d = 3 conditionally dominates d = 6 (same security guarantee, lower latency). The price of safety in this environment is about 2.96 s of median latency. Third, in S2b, where the action can be revoked, the same d = 0 configuration becomes feasible. A change in the application's loss model thus changes the set of acceptable configurations even though the networks do not change at all (RQ2).

## 8.7 E5–E7: Resilience, Load and Gateway Cost

**E5 (attestor failure, C7).** With n = 5 and k = 3, and 0, 1 or 2 attestors offline, 30/30 events were delivered (d = 1, p50 2.06 s, p95 2.81 s). With 3 attestors offline, 0/30 were delivered: messages stay pending, but nothing is falsely accepted. This confirms that the threshold k determines both safety (C2) and liveness (C7): the system tolerates n − k failures without interrupting delivery.

**E6 (load, C6).** At an offered load of 2, 5, 10 and 20 events/s (d = 2, 20 s each), all events were delivered (40, 100, 200 and 400). L~safe~ p95 rose slightly: 3.79 s, 3.95 s, 4.03 s and 4.21 s. Saturation was not reached, so the throughput limit of this testbed was not determined.

**E7 (cryptography at the gateway, G0).** Verifying the Ed25519 device signature took 42 µs per message on average on one core of the virtual machine. This is negligible compared with L~safe~. Signing an attestation (secp256k1) took 2.7 ms in the pure-Python implementation used, without an optimised C library. These values hold for a general-purpose processor. Measurements on resource-constrained devices (e.g., ARM Cortex-M or Raspberry Pi class) are left for future work.

## 8.8 Limitations of the Experiments

The testbed uses local chains on one host, without network delay between components. Absolute latency values therefore do not carry over to public networks. What is representative are the ratios between components and the dependence on d. The attestors are simulated in the same process, so E5 measures the threshold logic, not geographically distributed failures. The reorg was induced by reverting to a snapshot, not by a real competing chain. The assumption of five independent organisations in Table 13 is part of the scenario, not a property of the testbed.

# 9 Discussion

## 9.1 Answers to the Research Questions

**RQ1.** The six dimensions (access, consensus, finality, governance, security architecture, execution and data) cover all root-cause classes in the eight analysed incidents: key control (H4/H5), proof verification (H2), upgrades (H4) and semantics (H6). For IoT, a separate provenance condition at the gateway (G0) is also needed, because none of the six network dimensions covers it on its own.

**RQ2.** The effects are explained architecturally and, where possible, measured. Finality changes the required confirmation depth and thus L~safe~ by approximately d × the block time (E1). A wrong confirmation depth leads to the acceptance of events that do not exist (E4). The attestation threshold determines the minimum coalition, the verification cost of about 7.6 thousand gas per signature (E2) and the failure tolerance (E5).

**RQ3.** HAEF is an executable procedure with proven properties: non-compensation, monotonicity in evidence and a sound coalition bound (Propositions 1–3). These properties were also checked with automated property-based tests.

**RQ4.** On eight incidents, the baseline accepted seven configurations, while HAEF declared none of them feasible. It rejected two using information available before the attack, and in all eight cases it set an evidence obligation that targets the actual root cause.

**RQ5.** On the testbed, a latency-only ranking selected the riskiest configuration. For irreversible actions, HAEF moved the choice to d = 3 at a cost of about 2.96 s of median latency, and for revocable actions it allowed d = 0.

## 9.2 Trade-Offs Between Security, Decentralisation and Performance

Terms such as "trustless", "decentralised" or "secure" are not binary architectural labels. A light client depends on a correct implementation of proof verification (BNB Token Hub) and has a high verification cost at the destination, which zero-knowledge designs try to reduce [34]. A committee depends on how keys are distributed across organisations (Ronin, Harmony), whether it uses a multisig or a threshold signature [35]. An optimistic system depends on correct upgrades (Nomad). Performance should therefore be compared only under equivalent security conditions. A short measured time may simply mean that weaker settlement was accepted earlier. High throughput in a synthetic test says nothing about delivery when a verifier fails.

## 9.3 Implications for Blockchain–IoT Architecture Design

Interoperability should be seen as one part of an evidence chain. The chain starts with a physical event, continues with the device signature and processing at the gateway, becomes an inclusion proof on the source ledger, and only then crosses to another ledger. Cross-chain verification checks the later links, but it cannot prove after the fact what the sensor actually measured. The results lead to four concrete recommendations: (i) the gateway should accept only readings signed by registered devices, which is also computationally cheap (E7); (ii) hashes and digests, not raw readings or IDs, should be written on-chain (G3); (iii) the confirmation depth should be derived from the application's loss model, not from a target latency (E4, Table 13); and (iv) the attestation threshold should be chosen from the minimum coalition of organisations and the required failure tolerance, and high-volume telemetry should be batched because of the linear verification cost (E2).

## 9.4 Novelty

HAEF does not introduce heterogeneity or multi-criteria evaluation as new concepts. Prior work offers good taxonomies [7,42] and criteria [9,18]. There are also detailed analyses of attacks [12,13], including reviews of the 2021–2022 hacks [14] and of the 2023 hacks [50]. IoT-specific cross-chain mechanisms exist as well [61,63]. What is new is that HAEF provides an executable chain of steps: from the differences of a concrete pair of networks, through non-compensatory conditions with proven properties and evidence obligations tied to known root-cause classes, to a scenario-dependent choice of criteria. To our knowledge, this is also the first retrospective validation of such a framework on real incidents combined with an experimental check on a blockchain–IoT testbed.

## 9.5 Threats to Validity and Future Work

*Construct validity.* The six dimensions may not capture all relevant differences, for example privacy-preserving proofs, data availability and identity interoperability. The baseline was defined by the authors; a differently written checklist might accept fewer configurations. *Internal validity.* The retrospective coding was done by one researcher, with a risk of hindsight bias. Experiments E4 and E2 are deterministic, and E1, E5 and E6 run on a single host. *External validity.* Eight incidents, four protocol families and one testbed do not cover all implementations. The testbed results are not absolute values for public networks. *Evidence validity.* Protocol documentation changes over time, so all claims are tied to a date and a version.

Future work includes: (i) a study in which three to five independent raters apply HAEF and the baseline to the same cases, measuring agreement (Fleiss κ) and the number of wrongly retained alternatives; (ii) more incidents and a control group of bridges without incidents, to estimate the false-alarm rate; (iii) repeating the experiments on public testnets and on real IoT devices; and (iv) a machine-readable registry of network profiles that is updated with new protocol versions.

# 10 Conclusion

This paper presented HAEF, a framework for evaluating interoperability in blockchain–IoT systems that uses the differences between concrete networks as an input to the evaluation. HAEF describes networks with typed profiles, activates versioned dependency rules, and checks seven non-compensatory feasibility conditions in three-valued logic, including the provenance of IoT data at the gateway. We proved three properties of the framework, and the implementation is publicly available. On eight real cross-chain bridge incidents, a fixed-criteria baseline accepted seven configurations. HAEF declared none of them feasible and, in every case, required evidence that targets the actual root cause. On the testbed, HAEF excluded the configuration that a latency-only ranking would choose and that accepted all events removed by a reorg. It also quantified the cost of a safe confirmation depth and of the attestation threshold. The main message for designers is that the suitability of an interoperability solution cannot be inferred from the protocol name. It depends on the pair of networks, the application requirements and the evidence about the concrete configuration.

::: {custom-style="BackMatter"}
**Acknowledgement:** [TO BE FILLED IN or removed]
:::

::: {custom-style="BackMatter"}
**Funding Statement:** [TO BE FILLED IN: funding source and grant number, or "The authors received no specific funding for this study."]
:::

::: {custom-style="BackMatter"}
**Author Contributions:** [TO BE FILLED IN using CRediT: conceptualisation, methodology, software, validation, writing, review.]
:::

::: {custom-style="BackMatter"}
**Availability of Data and Materials:** The code of the reference implementation, the coded incident cases, the testbed contracts and scripts, and the raw measurement results are available at [TO BE FILLED IN: repository URL and archive DOI].
:::

::: {custom-style="BackMatter"}
**Ethics Approval:** Not applicable.
:::

::: {custom-style="BackMatter"}
**Conflicts of Interest:** The authors declare no conflicts of interest to report regarding the present study.
:::

::: {custom-style="BackMatter"}
**Declaration of Generative AI Use:** [TO BE FILLED IN in line with the Tech Science Press policy: state exactly what AI tools were used for (e.g., help with testbed code, language editing, literature search) and that the authors checked all results and take full responsibility for the content.]
:::


# References {.unnumbered}

::: {custom-style="RefCMC"}
[1] Christidis K, Devetsikiotis M. Blockchains and smart contracts for the Internet of Things. IEEE Access. 2016;4:2292–2303. doi:10.1109/ACCESS.2016.2566339.
:::

::: {custom-style="RefCMC"}
[2] Reyna A, Martín C, Chen J, Soler E, Díaz M. On blockchain and its integration with IoT: challenges and opportunities. Future Gener Comput Syst. 2018;88:173–190. doi:10.1016/j.future.2018.05.046.
:::

::: {custom-style="RefCMC"}
[3] Ali MS, Vecchio M, Pincheira M, Dolui K, Antonelli F, Rehmani MH. Applications of blockchains in the Internet of Things: a comprehensive survey. IEEE Commun Surv Tutor. 2019;21(2):1676–1717. doi:10.1109/COMST.2018.2886932.
:::

::: {custom-style="RefCMC"}
[4] Fernández-Caramés TM, Fraga-Lamas P. A review on the use of blockchain for the Internet of Things. IEEE Access. 2018;6:32979–33001. doi:10.1109/ACCESS.2018.2842685.
:::

::: {custom-style="RefCMC"}
[5] Gholami M, Ghaffari A, Derakhshanfard N, İbrahimoğlu N, Pourhaji Kazem AA. Blockchain integration in IoT: applications, opportunities, and challenges. Comput Mater Contin. 2025;83(2):1561–1605. doi:10.32604/cmc.2025.063304.
:::

::: {custom-style="RefCMC"}
[6] Wüst K, Gervais A. Do you need a blockchain? In: 2018 Crypto Valley Conference on Blockchain Technology (CVCBT). IEEE; 2018:45–54. doi:10.1109/CVCBT.2018.00011.
:::

::: {custom-style="RefCMC"}
[7] Belchior R, Vasconcelos A, Guerreiro S, Correia M. A survey on blockchain interoperability: past, present, and future trends. ACM Comput Surv. 2021;54(8). doi:10.1145/3471140.
:::

::: {custom-style="RefCMC"}
[8] Zamyatin A, Al-Bassam M, Zindros D, Kokoris-Kogias E, Moreno-Sanchez P, Kiayias A, et al. SoK: communication across distributed ledgers. In: Financial Cryptography and Data Security. Lecture Notes in Computer Science. Vol. 12675. Springer; 2021:3–36. doi:10.1007/978-3-662-64331-0_1.
:::

::: {custom-style="RefCMC"}
[9] Yuan H, Fei S, Yan Z. Technologies of blockchain interoperability: a survey. Digit Commun Netw. 2025;11(1):210–224. doi:10.1016/j.dcan.2023.07.008.
:::

::: {custom-style="RefCMC"}
[10] Robinson P. Survey of crosschain communications protocols. Comput Netw. 2021;200:108488. doi:10.1016/j.comnet.2021.108488.
:::

::: {custom-style="RefCMC"}
[11] Wu TY, Xue Y, Li H, Kumari S, Por LY. A survey of multi-blockchain: architectures, technologies, and applications. Comput Mater Contin. 2026;87(3). doi:10.32604/cmc.2026.077332.
:::

::: {custom-style="RefCMC"}
[12] Notland JS, Li J, Nowostawski M, Haro PH. SoK: cross-chain bridging architectural design flaws and mitigations. Blockchain Res Appl. 2026;7(1):100315. doi:10.1016/j.bcra.2025.100315.
:::

::: {custom-style="RefCMC"}
[13] Zhang M, Zhang X, Zhang Y, Lin Z. Security of cross-chain bridges: attack surfaces, defenses, and open problems. In: Proceedings of the 27th International Symposium on Research in Attacks, Intrusions and Defenses (RAID). ACM; 2024:298–316. doi:10.1145/3678890.3678894.
:::

::: {custom-style="RefCMC"}
[14] Lee SS, Murashkin A, Derka M, Gorzny J. SoK: not quite water under the bridge: review of cross-chain bridge hacks. In: 2023 IEEE International Conference on Blockchain and Cryptocurrency (ICBC). IEEE; 2023:1–14. doi:10.1109/ICBC56567.2023.10174993.
:::

::: {custom-style="RefCMC"}
[15] Zhang J, Gao J, Li Y, Chen Z, Guan Z, Chen Z. Xscope: hunting for cross-chain bridge attacks. In: Proceedings of the 37th IEEE/ACM International Conference on Automated Software Engineering (ASE). ACM; 2022:1–4. doi:10.1145/3551349.3559520.
:::

::: {custom-style="RefCMC"}
[16] Zhou L, Xiong X, Ernstberger J, Chaliasos S, Wang Z, Wang Y, et al. SoK: decentralized finance (DeFi) attacks. In: 2023 IEEE Symposium on Security and Privacy (SP). IEEE; 2023:2444–2461. doi:10.1109/SP46215.2023.10179435.
:::

::: {custom-style="RefCMC"}
[17] Kotey SD, Tchao ET, Ahmed AR, Agbemenu AS, Nunoo-Mensah H, Sikora A, et al. Blockchain interoperability: the state of heterogenous blockchain-to-blockchain communication. IET Commun. 2023;17(8):891–914. doi:10.1049/cmu2.12594.
:::

::: {custom-style="RefCMC"}
[18] Llambias G, González L, Ruggia R. Blockchain interoperability: a feature-based classification framework and challenges ahead. CLEI Electron J. 2022;25(3). Published online 2023. doi:10.19153/cleiej.25.3.4.
:::

::: {custom-style="RefCMC"}
[19] Dai HN, Zheng Z, Zhang Y. Blockchain for Internet of Things: a survey. IEEE Internet Things J. 2019;6(5):8076–8094. doi:10.1109/JIOT.2019.2920987.
:::

::: {custom-style="RefCMC"}
[20] Panarello A, Tapas N, Merlino G, Longo F, Puliafito A. Blockchain and IoT integration: a systematic survey. Sensors. 2018;18(8):2575. doi:10.3390/s18082575.
:::

::: {custom-style="RefCMC"}
[21] Fagan M, Megas KN, Scarfone K, Smith M. IoT device cybersecurity capability core baseline. NIST Interagency/Internal Report 8259A. National Institute of Standards and Technology; 2020. doi:10.6028/NIST.IR.8259A.
:::

::: {custom-style="RefCMC"}
[22] Yaga D, Mell P, Roby N, Scarfone K. Blockchain Technology Overview. NIST Interagency/Internal Report 8202. National Institute of Standards and Technology; 2018. doi:10.6028/NIST.IR.8202.
:::

::: {custom-style="RefCMC"}
[23] Herlihy M. Atomic cross-chain swaps. In: Proceedings of the 2018 ACM Symposium on Principles of Distributed Computing (PODC). ACM; 2018:245–254. doi:10.1145/3212734.3212736.
:::

::: {custom-style="RefCMC"}
[24] Pillai B, Biswas K, Muthukkumarasamy V. Cross-chain interoperability among blockchain-based systems using transactions. Knowl Eng Rev. 2020;35:e23. doi:10.1017/S0269888920000314.
:::

::: {custom-style="RefCMC"}
[25] Zamyatin A, Harz D, Lind J, Panayiotou P, Gervais A, Knottenbelt W. XCLAIM: trustless, interoperable, cryptocurrency-backed assets. In: 2019 IEEE Symposium on Security and Privacy (SP). IEEE; 2019:193–210. doi:10.1109/SP.2019.00085.
:::

::: {custom-style="RefCMC"}
[26] Back A, Corallo M, Dashjr L, Friedenbach M, Maxwell G, Miller A, et al. Enabling blockchain innovations with pegged sidechains. Blockstream whitepaper. 2014 [cited 2026 Dec 14]. Available from: https://blockstream.com/sidechains.pdf
:::

::: {custom-style="RefCMC"}
[27] Gaži P, Kiayias A, Zindros D. Proof-of-stake sidechains. In: 2019 IEEE Symposium on Security and Privacy (SP). IEEE; 2019:139–156. doi:10.1109/SP.2019.00040.
:::

::: {custom-style="RefCMC"}
[28] Singh A, Click K, Parizi RM, Zhang Q, Dehghantanha A, Choo KKR. Sidechain technologies in blockchain networks: an examination and state-of-the-art review. J Netw Comput Appl. 2020;149:102471. doi:10.1016/j.jnca.2019.102471.
:::

::: {custom-style="RefCMC"}
[29] Goes C. The interblockchain communication protocol: an overview. arXiv preprint arXiv:2006.15918. 2020. https://arxiv.org/abs/2006.15918.
:::

::: {custom-style="RefCMC"}
[30] Cosmos IBC Contributors. Inter-Blockchain Communication Protocol: ICS-004 channel and packet semantics (IBC Classic). Technical specification. https://github.com/cosmos/ibc/blob/main/spec/core/ics-004-channel-and-packet-semantics/README.md [cited 2026 Oct 20].
:::

::: {custom-style="RefCMC"}
[31] Cosmos SDK / IBC-Go Contributors. IBC-Go documentation: protocol overview, IBC Classic and IBC v2. Official documentation. https://docs.cosmos.network/ibc/latest/intro [cited 2026 Oct 20].
:::

::: {custom-style="RefCMC"}
[32] Essaid M, Kim J, Ju H. Inter-blockchain communication message relay time measurement and analysis in Cosmos. Appl Sci. 2023;13(20):11135. doi:10.3390/app132011135.
:::

::: {custom-style="RefCMC"}
[33] Frauenthaler P, Sigwart M, Spanring C, Sober M, Schulte S. ETH Relay: a cost-efficient relay for Ethereum-based blockchains. In: 2020 IEEE International Conference on Blockchain (Blockchain). IEEE; 2020:204–213. doi:10.1109/Blockchain50366.2020.00032.
:::

::: {custom-style="RefCMC"}
[34] Xie T, Zhang J, Cheng Z, Zhang F, Zhang Y, Jia Y, et al. zkBridge: trustless cross-chain bridges made practical. In: Proceedings of the 2022 ACM SIGSAC Conference on Computer and Communications Security (CCS). ACM; 2022:3003–3017. doi:10.1145/3548606.3560652.
:::

::: {custom-style="RefCMC"}
[35] Gennaro R, Goldfeder S. Fast multiparty threshold ECDSA with fast trustless setup. In: Proceedings of the 2018 ACM SIGSAC Conference on Computer and Communications Security (CCS). ACM; 2018:1179–1194. doi:10.1145/3243734.3243859.
:::

::: {custom-style="RefCMC"}
[36] Boneh D, Lynn B, Shacham H. Short signatures from the Weil pairing. J Cryptol. 2004;17(4):297–319. doi:10.1007/s00145-004-0314-9.
:::

::: {custom-style="RefCMC"}
[37] Polkadot Developers. Cross-consensus messaging (XCM): message format and transport overview. Official developer documentation. https://github.com/polkadot-developers/substrate-docs/blob/main/content/md/en/docs/learn/xcm-communication.md [cited 2026 Oct 20].
:::

::: {custom-style="RefCMC"}
[38] Polkadot Wiki Contributors. XCM transport methods: XCMP, HRMP, and vertical message passing. Technical documentation. https://wiki.polkadot.com/learn/learn-xcm-transport/ [cited 2026 Oct 20].
:::

::: {custom-style="RefCMC"}
[39] Li Y, Jia L, Feng J, Liao Z, Sun Y. XIR: a framework for interoperability across cross-chain protocols based on a verifiable intermediate representation. Blockchain Res Appl. 2026:100580. doi:10.1016/j.bcra.2026.100580.
:::

::: {custom-style="RefCMC"}
[40] Wang G, Wang Q, Chen S. Exploring blockchains interoperability: a systematic survey. ACM Comput Surv. 2023;55(13s):1–38. doi:10.1145/3582882.
:::

::: {custom-style="RefCMC"}
[41] Kannengießer N, Pfister M, Greulich M, Lins S, Sunyaev A. Bridges between islands: cross-chain technology for distributed ledger technology. In: Proceedings of the 53rd Hawaii International Conference on System Sciences (HICSS). 2020. doi:10.24251/HICSS.2020.652.
:::

::: {custom-style="RefCMC"}
[42] Li W, Liu Z, Chen J, Liu Z, He Q. Towards blockchain interoperability: a comprehensive survey on cross-chain solutions. Blockchain Res Appl. 2025;6(3):100286. doi:10.1016/j.bcra.2025.100286.
:::

::: {custom-style="RefCMC"}
[43] Augusto A, Belchior R, Correia M, Vasconcelos A, Zhang L, Hardjono T. SoK: security and privacy of blockchain interoperability. In: 2024 IEEE Symposium on Security and Privacy (SP). IEEE; 2024:3840–3865. doi:10.1109/SP54263.2024.00255.
:::

::: {custom-style="RefCMC"}
[44] Haugum T, Hoff B, Alsadi M, Li J. Security and privacy challenges in blockchain interoperability: a multivocal literature review. In: Proceedings of the International Conference on Evaluation and Assessment in Software Engineering (EASE). ACM; 2022:347–356. doi:10.1145/3530019.3531345.
:::

::: {custom-style="RefCMC"}
[45] Dua A, Ang TF, Ku CS, Mohammed O, Luo Y, Chen J, et al. Security and privacy in permissioned blockchain interoperability: a systematic review. Comput Mater Contin. 2025;85(2):2579–2624. doi:10.32604/cmc.2025.070413.
:::

::: {custom-style="RefCMC"}
[46] Tian H, Li Z. A blockchain cross-chain transaction protection scheme based on FHE. Comput Mater Contin. 2025;82(3):3983–4002. doi:10.32604/cmc.2025.059103.
:::

::: {custom-style="RefCMC"}
[47] Cao YB, Chen XB, He YF, Liu LX, Che YM, Wang X, et al. A post-quantum cross-domain authentication scheme based on multi-chain architecture. Comput Mater Contin. 2024;78(2):2813–2827. doi:10.32604/cmc.2024.046816.
:::

::: {custom-style="RefCMC"}
[48] Cheng J, Zhang Y, Yuan Y, Li H, Tang X, Sheng VS, et al. PoEC: a cross-blockchain consensus mechanism for governing blockchain by blockchain. Comput Mater Contin. 2022;73(1):1385–1402. doi:10.32604/cmc.2022.026437.
:::

::: {custom-style="RefCMC"}
[49] Zhao S, Cao L, Li J, Wan J, Bai J. Cross-domain data traceability mechanism based on blockchain. Comput Mater Contin. 2023;76(2):2531–2549. doi:10.32604/cmc.2023.040776.
:::

::: {custom-style="RefCMC"}
[50] Belenkov N, Callens V, Murashkin A, Bak K, Derka M, Gorzny J, Lee SS. SoK: a review of cross-chain bridge hacks in 2023. arXiv preprint arXiv:2501.03423. 2025. https://arxiv.org/abs/2501.03423.
:::

::: {custom-style="RefCMC"}
[51] Li N, Qi M, Xu Z, Zhu X, Zhou W, Wen S, et al. Blockchain cross-chain bridge security: challenges, solutions, and future outlook. Distrib Ledger Technol Res Pract. 2025;4(1):1–34. doi:10.1145/3696429.
:::

::: {custom-style="RefCMC"}
[52] Atzei N, Bartoletti M, Cimoli T. A survey of attacks on Ethereum smart contracts (SoK). In: Principles of Security and Trust (POST 2017). Lecture Notes in Computer Science. Vol. 10204. Springer; 2017:164–186. doi:10.1007/978-3-662-54455-6_8.
:::

::: {custom-style="RefCMC"}
[53] Luu L, Chu DH, Olickel H, Saxena P, Hobor A. Making smart contracts smarter. In: Proceedings of the 2016 ACM SIGSAC Conference on Computer and Communications Security (CCS). ACM; 2016:254–269. doi:10.1145/2976749.2978309.
:::

::: {custom-style="RefCMC"}
[54] Daian P, Goldfeder S, Kell T, Li Y, Zhao X, Bentov I, et al. Flash Boys 2.0: frontrunning in decentralized exchanges, miner extractable value, and consensus instability. In: 2020 IEEE Symposium on Security and Privacy (SP). IEEE; 2020:910–927. doi:10.1109/SP40000.2020.00040.
:::

::: {custom-style="RefCMC"}
[55] Khan MA, Salah K. IoT security: review, blockchain solutions, and open challenges. Future Gener Comput Syst. 2018;82:395–411. doi:10.1016/j.future.2017.11.022.
:::

::: {custom-style="RefCMC"}
[56] Novo O. Blockchain meets IoT: an architecture for scalable access management in IoT. IEEE Internet Things J. 2018;5(2):1184–1195. doi:10.1109/JIOT.2018.2812239.
:::

::: {custom-style="RefCMC"}
[57] Tian H, Tian J. A blockchain-based access control scheme for reputation value attributes of the Internet of Things. Comput Mater Contin. 2024;78(1):1297–1310. doi:10.32604/cmc.2024.047058.
:::

::: {custom-style="RefCMC"}
[58] Hussain HA, Mansor Z, Shukur Z, Jafar U. Ether-IoT: a realtime lightweight and scalable blockchain-enabled cache algorithm for IoT access control. Comput Mater Contin. 2023;75(2):3797–3815. doi:10.32604/cmc.2023.034671.
:::

::: {custom-style="RefCMC"}
[59] Odeh A, Abu Taleb A. Federated learning and blockchain framework for scalable and secure IoT access control. Comput Mater Contin. 2025;84(1):447–461. doi:10.32604/cmc.2025.065426.
:::

::: {custom-style="RefCMC"}
[60] Dorri A, Kanhere SS, Jurdak R, Gauravaram P. Blockchain for IoT security and privacy: the case study of a smart home. In: 2017 IEEE International Conference on Pervasive Computing and Communications Workshops (PerCom Workshops). IEEE; 2017:618–623. doi:10.1109/PERCOMW.2017.7917634.
:::

::: {custom-style="RefCMC"}
[61] Jiang Y, Wang C, Wang Y, Gao L. A cross-chain solution to integrating multiple blockchains for IoT data management. Sensors. 2019;19(9):2042. doi:10.3390/s19092042.
:::

::: {custom-style="RefCMC"}
[62] Lin T, Yang X, Wang T, Peng T, Xu F, Lao S, et al. Implementation of high-performance blockchain network based on cross-chain technology for IoT applications. Sensors. 2020;20(11):3268. doi:10.3390/s20113268.
:::

::: {custom-style="RefCMC"}
[63] Shao S, Chen F, Xiao X, Gu W, Lu Y, Wang S, et al. IBE-BCIOT: an IBE based cross-chain communication mechanism of blockchain in IoT. World Wide Web. 2021;24(5):1665–1690. doi:10.1007/s11280-021-00864-9.
:::

::: {custom-style="RefCMC"}
[64] Yang Y, Bai F, Yu Z, Shen T, Liu Y, Gong B. An anonymous and supervisory cross-chain privacy protection protocol for zero-trust IoT application. ACM Trans Sens Netw. 2024;20(2):1–20. doi:10.1145/3583073.
:::

::: {custom-style="RefCMC"}
[65] Zhang Y, Wang Y, Lu J, Zhang H. Blockchain-enhanced cross-chain storage and access for industrial Internet of Things data. Computers. 2026;15(10):727. doi:10.3390/computers15100727.
:::

::: {custom-style="RefCMC"}
[66] He Y, Zhang C, Wu B, Yang Y, Xiao K, Li H. A cross-chain trusted reputation scheme for a shared charging platform based on blockchain. IEEE Internet Things J. 2022;9(11):7989–8000. doi:10.1109/JIOT.2021.3099898.
:::

::: {custom-style="RefCMC"}
[67] Darshan M, Amet M, Srivastava G, Crichigno J. An architecture that enables cross-chain interoperability for next-gen blockchain systems. IEEE Internet Things J. 2023;10(20):18282–18291. doi:10.1109/JIOT.2023.3279693.
:::

::: {custom-style="RefCMC"}
[68] Guo S, Wang F, Zhang N, Qi F, Qiu X. Master-slave chain based trusted cross-domain authentication mechanism in IoT. J Netw Comput Appl. 2020;172:102812. doi:10.1016/j.jnca.2020.102812.
:::

::: {custom-style="RefCMC"}
[69] Luo D, Cai Q, Sun G, Yu H, Niyato D. Split-chain-based efficient blockchain-assisted cross-domain authentication for IoT. IEEE Trans Netw Serv Manag. 2024;21(3):3209–3223. doi:10.1109/TNSM.2024.3379587.
:::

::: {custom-style="RefCMC"}
[70] Liu S, Rao S, Wang XA, Tian K, Wang Y. PQ-BCDA: a post-quantum blockchain based cross-domain authentication scheme for Internet of Things. Internet Things. 2025;33:101737. doi:10.1016/j.iot.2025.101737.
:::

::: {custom-style="RefCMC"}
[71] Luo F, Huang R, Chen Y. BLECA: a blockchain-based lightweight and efficient cross-domain authentication scheme for smart parks. Comput Mater Contin. 2023;77(2):1815–1835. doi:10.32604/cmc.2023.041676.
:::

::: {custom-style="RefCMC"}
[72] Li Z, Liu X, Zhang N, Wei Z. Blockchain-based certificateless cross-domain authentication scheme in the industrial Internet of Things. Comput Mater Contin. 2024;80(3):3835–3854. doi:10.32604/cmc.2024.053950.
:::

::: {custom-style="RefCMC"}
[73] Fagan M, Marron J, Brady KG, Cuthill BB, Megas KN, Herold R. IoT device cybersecurity guidance for the federal government: establishing IoT device cybersecurity requirements. NIST Special Publication 800-213. National Institute of Standards and Technology; 2021. doi:10.6028/NIST.SP.800-213.
:::

::: {custom-style="RefCMC"}
[74] Buterin V, Griffith V. Casper the friendly finality gadget. arXiv preprint arXiv:1710.09437. 2017. https://arxiv.org/abs/1710.09437.
:::

::: {custom-style="RefCMC"}
[75] Stewart A, Kokoris-Kogia E. GRANDPA: a Byzantine finality gadget. arXiv preprint arXiv:2007.01560. 2020. https://arxiv.org/abs/2007.01560.
:::

::: {custom-style="RefCMC"}
[76] Neu J, Tas EN, Tse D. Ebb-and-flow protocols: a resolution of the availability-finality dilemma. In: 2021 IEEE Symposium on Security and Privacy (SP). IEEE; 2021:446–465. doi:10.1109/SP40001.2021.00045.
:::

::: {custom-style="RefCMC"}
[77] Li R, Ding J, Wang Q, Jia K, Zhang H, Duan S. Does finality gadget finalize your block? A case study of Binance consensus. In: Proceedings of the 34th USENIX Security Symposium. USENIX Association; 2025:4109–4125.
:::

::: {custom-style="RefCMC"}
[78] Zarick R, Pellegrino B, Zhang I, Kim T, Banister C. LayerZero. arXiv preprint arXiv:2312.09118. 2023. https://arxiv.org/abs/2312.09118.
:::

::: {custom-style="RefCMC"}
[79] LayerZero Labs. Security stack: Decentralized Verifier Networks (DVNs). LayerZero v2 official documentation. https://docs.layerzero.network/v2/concepts/modular-security/security-stack-dvns [cited 2026 Oct 20].
:::

::: {custom-style="RefCMC"}
[80] Chainlink Labs. Cross-Chain Interoperability Protocol (CCIP): CCIP 2.0 architecture overview. Official documentation. https://docs.chain.link/ccip/concepts/architecture/overview [cited 2026 Oct 20].
:::

::: {custom-style="RefCMC"}
[81] Chainlink Labs. CCIP service responsibility: shared accountability model. Official documentation. https://docs.chain.link/ccip/concepts/service-responsibility [cited 2026 Oct 20].
:::

::: {custom-style="RefCMC"}
[82] Chainlink Labs. Announcing CCIP 2.0. Chainlink developer release notes. 28 September 2026 [cited 2026 Oct 27]. Available from: https://docs.chain.link/changelog/announcing-ccip-2-0-8b9be
:::

::: {custom-style="RefCMC"}
[83] Chainlink Labs. CCIP execution latency: finality by chain. Official technical documentation [cited 2026 Oct 27]. Available from: https://docs.chain.link/ccip/concepts/execution-latency/finality-by-chain
:::

::: {custom-style="RefCMC"}
[84] Hevner AR, March ST, Park J, Ram S. Design science in information systems research. MIS Q. 2004;28(1):75–105. doi:10.2307/25148625.
:::

::: {custom-style="RefCMC"}
[85] Peffers K, Tuunanen T, Rothenberger MA, Chatterjee S. A design science research methodology for information systems research. J Manag Inf Syst. 2007;24(3):45–77. doi:10.2753/MIS0742-1222240302.
:::

::: {custom-style="RefCMC"}
[86] Gregor S, Hevner AR. Positioning and presenting design science research for maximum impact. MIS Q. 2013;37(2):337–355. doi:10.25300/MISQ/2013/37.2.01.
:::

::: {custom-style="RefCMC"}
[87] Venable J, Pries-Heje J, Baskerville R. FEDS: a framework for evaluation in design science research. Eur J Inf Syst. 2016;25(1):77–89. doi:10.1057/ejis.2014.36.
:::

::: {custom-style="RefCMC"}
[88] Page MJ, McKenzie JE, Bossuyt PM, Boutron I, Hoffmann TC, Mulrow CD, et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. BMJ. 2021;372:n71. doi:10.1136/bmj.n71.
:::

::: {custom-style="RefCMC"}
[89] Androulaki E, Barger A, Bortnikov V, Cachin C, Christidis K, De Caro A, et al. Hyperledger Fabric: a distributed operating system for permissioned blockchains. In: Proceedings of the Thirteenth EuroSys Conference. ACM; 2018. doi:10.1145/3190508.3190538.
:::

::: {custom-style="RefCMC"}
[90] Lamport L, Shostak R, Pease M. The Byzantine generals problem. ACM Trans Program Lang Syst. 1982;4(3):382–401. doi:10.1145/357172.357176.
:::

::: {custom-style="RefCMC"}
[91] Castro M, Liskov B. Practical Byzantine fault tolerance and proactive recovery. ACM Trans Comput Syst. 2002;20(4):398–461. doi:10.1145/571637.571640.
:::

::: {custom-style="RefCMC"}
[92] Yin M, Malkhi D, Reiter MK, Gueta GG, Abraham I. HotStuff: BFT consensus with linearity and responsiveness. In: Proceedings of the 2019 ACM Symposium on Principles of Distributed Computing (PODC). ACM; 2019:347–356. doi:10.1145/3293611.3331591.
:::

::: {custom-style="RefCMC"}
[93] Nakamoto S. Bitcoin: a peer-to-peer electronic cash system. 2008. Available from: https://bitcoin.org/bitcoin.pdf
:::

::: {custom-style="RefCMC"}
[94] Garay J, Kiayias A, Leonardos N. The Bitcoin backbone protocol: analysis and applications. In: Advances in Cryptology – EUROCRYPT 2015. Lecture Notes in Computer Science. Vol. 9057. Springer; 2015:281–310. doi:10.1007/978-3-662-46803-6_10.
:::

::: {custom-style="RefCMC"}
[95] Gervais A, Karame GO, Wüst K, Glykantzis V, Ritzdorf H, Capkun S. On the security and performance of proof of work blockchains. In: Proceedings of the 2016 ACM SIGSAC Conference on Computer and Communications Security (CCS). ACM; 2016:3–16. doi:10.1145/2976749.2978341.
:::

::: {custom-style="RefCMC"}
[96] Fischer MJ, Lynch NA, Paterson MS. Impossibility of distributed consensus with one faulty process. J ACM. 1985;32(2):374–382. doi:10.1145/3149.214121.
:::

::: {custom-style="RefCMC"}
[97] Kudelski Security. Quick analysis of the Wormhole attack. 6 February 2022 [cited 2026 Dec 11]. Available from: https://kudelskisecurity.com/research/quick-analysis-of-the-wormhole-attack
:::

::: {custom-style="RefCMC"}
[98] Nomad. Nomad bridge hack: root cause analysis. 5 August 2022 [cited 2026 Dec 11]. Available from: https://medium.com/nomad-xyz-blog/nomad-bridge-hack-root-cause-analysis-875ad2e5aacd
:::

::: {custom-style="RefCMC"}
[99] Claessen K, Hughes J. QuickCheck: a lightweight tool for random testing of Haskell programs. In: Proceedings of the Fifth ACM SIGPLAN International Conference on Functional Programming (ICFP). ACM; 2000:268–279. doi:10.1145/351240.351266.
:::

::: {custom-style="RefCMC"}
[100] MacIver DR, Hatfield-Dodds Z, et al. Hypothesis: a new approach to property-based testing. J Open Source Softw. 2019;4(43):1891. doi:10.21105/joss.01891.
:::

::: {custom-style="RefCMC"}
[101] Saaty TL. How to make a decision: the analytic hierarchy process. Eur J Oper Res. 1990;48(1):9–26. doi:10.1016/0377-2217(90)90057-I.
:::

::: {custom-style="RefCMC"}
[102] Greco S, Słowiński R, Wallenius J. Fifty years of multiple criteria decision analysis: from classical methods to robust ordinal regression. Eur J Oper Res. 2025;323(2):351–377. doi:10.1016/j.ejor.2024.07.038.
:::

::: {custom-style="RefCMC"}
[103] Ronin Network. Back to building: Ronin security breach postmortem. 2022 [cited 2026 Dec 11]. Available from: https://roninchain.com/blog/posts/back-to-building-ronin-security-breach-6513cc78a5edc1001b03c364
:::

::: {custom-style="RefCMC"}
[104] The Block. Harmony's $100 million hacker took control of its multi-signature wallet, analysts say. 24 June 2022 [cited 2026 Dec 11]. Available from: https://www.theblock.co/post/154029/harmonys-100-million-hacker-took-control-of-its-multi-signature-wallet-analysts-say
:::

::: {custom-style="RefCMC"}
[105] Halborn. Explained: the BNB Chain hack (October 2022). 2022 [cited 2026 Dec 11]. Available from: https://www.halborn.com/blog/post/explained-the-bnb-chain-hack-october-2022
:::

::: {custom-style="RefCMC"}
[106] Blockworks. Multichain: arrested founder and family held all the keys. 14 July 2023 [cited 2026 Dec 11]. Available from: https://blockworks.com/news/multichain-founder-family-arrested
:::

::: {custom-style="RefCMC"}
[107] Bernstein DJ, Duif N, Lange T, Schwabe P, Yang BY. High-speed high-security signatures. J Cryptogr Eng. 2012;2(2):77–89. doi:10.1007/s13389-012-0027-1.
:::

::: {custom-style="RefCMC"}
[108] Josefsson S, Liusvaara I. Edwards-curve digital signature algorithm (EdDSA). RFC 8032. Internet Engineering Task Force; 2017. doi:10.17487/RFC8032.
:::

::: {custom-style="RefCMC"}
[109] Swende MH, Johnson N. ERC-191: signed data standard. Ethereum Improvement Proposals. 2016 [cited 2026 Dec 11]. Available from: https://eips.ethereum.org/EIPS/eip-191
:::
