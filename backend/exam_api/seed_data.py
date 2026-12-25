"""
Idempotent database seeder for the Telangana JNTU R22 Online Quiz & Examination Portal.
Includes:
  - 4 Colleges: GNITC, GNIT, GNU, JNTUH
  - 8 Branches: CSE, ECE, CSM, CSD, IT, EEE, MECH, CIVIL
  - 8 Semesters (4 years x 2 semesters, matching Screenshot 3)
  - Full JNTU R22 curricula across CSE (all 8 sems), ECE (all 8 sems),
    plus CSM, CSD, IT, EEE, MECH, CIVIL
  - Rich hand-crafted MCQs, Part B descriptive exam questions, & question bank items
  - Realistic demo attempts under `demo-gnitc` so Dashboard analytics can be explored immediately
"""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .gemini_service import compute_r22_grade
from .models import (
    AttemptAnswer,
    Branch,
    College,
    DescriptiveQuestion,
    Question,
    QuestionBankItem,
    Quiz,
    QuizAttempt,
    Semester,
    StudentProfile,
    Subject,
    SyllabusUnit,
)
from .seed_data_cs5 import CSE_SEM5_SUBJECTS


COLLEGES = [
    ("GNITC", "Guru Nanak Institutions Technical Campus", "Ibrahimpatnam, Hyderabad", "Autonomous · Affiliated to JNTUH · R22", "🏛️", 1),
    ("GNIT", "Guru Nanak Institute of Technology", "Ibrahimpatnam, Hyderabad", "NAAC Accredited · JNTUH R22", "🏫", 2),
    ("GNU", "Guru Nanak University", "Ibrahimpatnam, Hyderabad", "State Private University · Telangana", "🎓", 3),
    ("JNTUH", "JNTUH University College of Engineering", "Kukatpally, Hyderabad", "Constituent College · R22 Regulation", "📚", 4),
]

BRANCHES = [
    ("CSE", "Computer Science & Engineering", "Algorithms, Systems, AI & Cloud", "💻", "#2563EB", 1),
    ("ECE", "Electronics & Communication Engineering", "Circuits, VLSI, Signals & IoT", "📡", "#0891B2", 2),
    ("CSM", "CSE (Artificial Intelligence & ML)", "ML, Deep Learning, NLP & Vision", "🤖", "#7C3AED", 3),
    ("CSD", "CSE (Data Science)", "Analytics, Big Data, Mining & Stats", "📊", "#059669", 4),
    ("IT", "Information Technology", "Web Tech, Networks & Software", "🌐", "#D97706", 5),
    ("EEE", "Electrical & Electronics Engineering", "Power Systems, Machines & Drives", "⚡", "#EA580C", 6),
    ("MECH", "Mechanical Engineering", "Thermo, CAD/CAM & Manufacturing", "⚙️", "#4B5563", 7),
    ("CIVIL", "Civil Engineering", "Structures, Geotech & Surveying", "🏗️", "#92400E", 8),
]

SEMESTERS = [
    (1, "1ST YEAR", "Semester 1", "I-I", "green"),
    (2, "1ST YEAR", "Semester 2", "I-II", "blue"),
    (3, "2ND YEAR", "Semester 3", "II-I", "orange"),
    (4, "2ND YEAR", "Semester 4", "II-II", "pink"),
    (5, "3RD YEAR", "Semester 5", "III-I", "green"),
    (6, "3RD YEAR", "Semester 6", "III-II", "blue"),
    (7, "4TH YEAR", "Semester 7", "IV-I", "orange"),
    (8, "4TH YEAR", "Semester 8", "IV-II", "pink"),
]


# Curated compact subject catalog format:
# (code, ref_code, name, credits, type, icon, color, desc, units_list)
# units_list: list of 5 tuples (unit_num, title, topics_str)

def _mk_units(*items):
    return [(idx + 1, title, topics, [t.strip() for t in topics.split(";")[:4]]) for idx, (title, topics) in enumerate(items)]


CSE_OTHER_SEMS = {
    1: [
        ("MA101BS", "MA101BS", "Matrices and Calculus", 4.0, "BS", "📐", "#059669", "Linear algebra, rank, eigenvalues, mean value theorems, and multiple integrals.",
         _mk_units(("Matrices", "Rank by echelon/normal form; Gauss-Jordan inverse; Homogeneous & non-homogeneous systems; Gauss-Seidel"),
                   ("Eigenvalues & Eigenvectors", "Properties; Cayley-Hamilton theorem; Diagonalization; Quadratic to canonical form"),
                   ("Calculus", "Rolle's, Lagrange's & Cauchy's MVTs; Taylor's & Maclaurin's series; Beta and Gamma functions"),
                   ("Multivariable Calculus", "Partial derivatives; Total derivative; Jacobian; Maxima & minima via Lagrange multipliers"),
                   ("Multiple Integrals", "Double & triple integrals; Change of order; Area and volume applications"))),
        ("CH102BS", "CH102BS", "Engineering Chemistry", 4.0, "BS", "🧪", "#0D9488", "Water treatment, battery chemistry, corrosion, polymers, energy sources, and smart materials.",
         _mk_units(("Water & its Treatment", "Hardness & EDTA estimation; Boiler troubles; Zeolite & Ion-exchange; Chlorination"),
                   ("Battery Chemistry & Corrosion", "Lead-acid, Li-ion, H2-O2 fuel cells; Galvanic & waterline corrosion; Cathodic protection"),
                   ("Polymeric Materials", "Addition & condensation polymerization; Bakelite, Nylon-6,6, Teflon; Biodegradable polymers"),
                   ("Energy Sources", "Calorific value; Proximate/ultimate coal analysis; Petroleum cracking; LPG/CNG; Biodiesel"),
                   ("Engineering Materials", "Portland cement setting; Smart materials; Lubricants & viscosity/flash point"))),
        ("CS103ES", "CS103ES", "Programming for Problem Solving", 3.0, "ES", "💻", "#2563EB", "C programming fundamentals, loops, arrays, strings, functions, pointers, structures, and file I/O.",
         _mk_units(("Introduction & Control Flow", "Flowcharts; Algorithms; C data types; Operators; Branching & loops"),
                   ("Arrays & Strings", "1D/2D arrays; Matrix operations; String functions; Searching & sorting basics"),
                   ("Functions & Recursion", "Call by value/reference; Storage classes; Recursive problems (factorial, Fibonacci, Towers of Hanoi)"),
                   ("Pointers & Dynamic Memory", "Pointer arithmetic; Pointers to arrays; malloc, calloc, realloc, free"),
                   ("Structures, Unions & Files", "Nested structures; Unions vs structures; fopen, fread, fwrite, fseek file handling"))),
        ("EE104ES", "EE104ES", "Basic Electrical Engineering", 2.0, "ES", "⚡", "#D97706", "DC/AC circuits, network theorems, single-phase transformers, DC/AC machines, and earthing.",
         _mk_units(("DC Circuits", "Ohm's law; KCL/KVL; Superposition & Thevenin's theorems; Star-Delta"),
                   ("AC Circuits", "RMS & average values; Phasors; RLC series/parallel resonance; Power factor"),
                   ("Transformers", "Ideal/practical transformer; EMF equation; Losses & efficiency; Auto-transformer"),
                   ("Electrical Machines", "Three-phase induction motor; Slip-torque; Synchronous generator; DC motors"),
                   ("Electrical Installations", "MCB, ELCB, Fuse; Types of wiring; Earthing; Battery backup sizing"))),
    ],
    2: [
        ("MA201BS", "MA201BS", "Ordinary Differential Equations & Vector Calculus", 4.0, "BS", "📈", "#2563EB", "First/higher order ODEs, Laplace transforms, vector differentiation, and integral theorems.",
         _mk_units(("First Order ODEs", "Exact & Bernoulli equations; Newton's law of cooling; Orthogonal trajectories"),
                   ("Higher Order Linear ODEs", "Constant coefficients; Variation of parameters; Cauchy-Euler equations"),
                   ("Laplace Transforms", "Shifting theorems; Unit step & Dirac delta; Inverse Laplace & convolution"),
                   ("Vector Differentiation", "Gradient, Divergence, Curl; Laplacian; Scalar potential"),
                   ("Vector Integration", "Line, surface, volume integrals; Green's, Stokes', and Gauss Divergence theorems"))),
        ("PH202BS", "PH202BS", "Applied Physics", 4.0, "BS", "🔬", "#7C3AED", "Quantum mechanics, semiconductors, dielectrics, magnetics, fiber optics, and lasers.",
         _mk_units(("Quantum Physics & Solids", "Planck's law; de Broglie waves; Schrödinger 1D box; Energy bands"),
                   ("Semiconductors & Devices", "Intrinsic/extrinsic carriers; Hall effect; PN, Zener, LED, Solar cell"),
                   ("Dielectrics & Magnetics", "Polarizations; Clausius-Mossotti; Ferro/paramagnetic domains"),
                   ("Fiber Optics & Holography", "Total internal reflection; Acceptance angle; Numerical aperture; Losses"),
                   ("Lasers", "Stimulated emission; Einstein coefficients; Ruby, He-Ne & Semiconductor lasers"))),
        ("EN203HS", "EN203HS", "English for Skill Enhancement", 2.0, "HS", "📝", "#0891B2", "Technical vocabulary, grammar, formal reading comprehension, and professional writing.",
         _mk_units(("Vocabulary & Word Formation", "Prefixes/suffixes; Synonyms; Homonyms; Technical jargon"),
                   ("Sentence Structure", "Modifiers; Parallelism; Active-passive; Subject-verb agreement"),
                   ("Reading Strategies", "Skimming & scanning; Inference; Critical reading of scientific passages"),
                   ("Writing Skills", "Paragraph cohesion; Précis writing; Technical essay structure"),
                   ("Professional Communication", "Emails; SOPs; Technical reports; Presentation etiquette"))),
        ("EC204ES", "EC204ES", "Electronic Devices and Circuits", 2.0, "ES", "🔌", "#EA580C", "Diodes, rectifiers, BJT biasing & amplifiers, JFET/MOSFET basics, and oscillators.",
         _mk_units(("PN Junction Diodes", "V-I characteristics; Zener voltage regulation; Half/Full wave rectifiers"),
                   ("BJT Fundamentals", "CB/CE/CC configurations; Transistor as switch & amplifier"),
                   ("Biasing & Stabilization", "Fixed bias; Voltage divider bias; Stability factor; Thermal runaway"),
                   ("FETs & MOSFETs", "JFET drain characteristics; Depletion & Enhancement MOSFET"),
                   ("Special Devices & Oscillators", "SCR; Tunnel diode; Varactor; Feedback & RC phase shift oscillators"))),
    ],
    3: [
        ("CS301PC", "CS301PC", "Digital Electronics", 3.0, "Core", "🔲", "#EA580C", "Number systems, Boolean minimization, K-maps, combinational & sequential logic circuits.",
         _mk_units(("Number Systems & Boolean Algebra", "Binary/Hex/BCD; Gray code; De Morgan's laws; Canonical SOP/POS"),
                   ("Gate-Level Minimization", "2/3/4-variable K-Maps; Don't cares; Quine-McCluskey basics"),
                   ("Combinational Circuits", "Adders/Subtractors; Multiplexers; Decoders; Encoders; Comparators"),
                   ("Sequential Circuits", "Latches; SR/JK/D/T Flip-flops; Registers; Ripple & synchronous counters"),
                   ("FSM & Memory Devices", "Mealy vs Moore machines; State reduction; ROM, PLA, PAL"))),
        ("CS302PC", "CS302PC", "Data Structures", 3.0, "Core", "🌳", "#059669", "Linked lists, stacks, queues, hashing, BST/AVL/B-Trees, graphs, sorting, and pattern matching.",
         _mk_units(("Linear Lists, Stacks & Queues", "ADTs; Singly/doubly linked lists; Array & linked stacks/queues"),
                   ("Dictionaries & Hashing", "Skip lists; Hash functions; Linear/quadratic probing; Double hashing"),
                   ("Trees & Balanced Trees", "Binary tree traversals; BST; AVL rotations; B-Trees & B+ Trees"),
                   ("Graphs & Traversals", "Adjacency matrix/list; BFS; DFS; Connected components"),
                   ("Sorting & Pattern Matching", "Merge/Quick/Heap/Radix sort; Boyer-Moore & KMP algorithms"))),
        ("CS303BS", "CS303BS", "Computer Oriented Statistical Methods", 4.0, "BS", "📉", "#0284C7", "Probability, random variables, distributions, hypothesis testing, and Markov chains.",
         _mk_units(("Probability", "Conditional probability; Bayes theorem; Random variables; PDF/CDF"),
                   ("Distributions", "Binomial, Poisson, Normal, Uniform & Exponential distributions"),
                   ("Sampling & Estimation", "Central Limit Theorem; Confidence intervals; t/F/chi-square stats"),
                   ("Testing of Hypothesis", "Null/alternate hypotheses; z-test, t-test, ANOVA, Chi-square"),
                   ("Stochastic Processes", "Markov chains; Transition probability matrix; Steady-state vectors"))),
        ("CS304PC", "CS304PC", "Computer Organization and Architecture", 3.0, "Core", "🖥️", "#4F46E5", "Instruction cycles, RTL, CPU addressing modes, Booth multiplication, cache, and DMA I/O.",
         _mk_units(("Register Transfer & Basic Computer", "Instruction codes; Timing/control; RTL; Micro-operations"),
                   ("CPU & Microprogrammed Control", "Addressing modes; RISC vs CISC; Instruction formats; Control memory"),
                   ("Computer Arithmetic", "Signed arithmetic; Booth's multiplication; Restoring/non-restoring division"),
                   ("Memory Organization", "Memory hierarchy; Cache mapping (direct, associative, set); Virtual memory"),
                   ("I/O & Multiprocessors", "Interrupts; DMA controller; Asynchronous transfer; Interconnection structures"))),
        ("CS305PC", "CS305PC", "OOP through Java", 3.0, "Core", "☕", "#D97706", "Java OOP principles, inheritance, interfaces, exceptions, multithreading, Swing, and JDBC.",
         _mk_units(("OOP & Java Basics", "Classes/objects; Constructors; Overloading; static/final; Strings"),
                   ("Inheritance, Packages & Interfaces", "super; Overriding; Dynamic dispatch; Abstract classes; Interfaces"),
                   ("Exceptions & Multithreading", "try/catch/finally; Custom exceptions; Thread/Runnable; Synchronization"),
                   ("Event Handling & AWT", "Delegation event model; Listeners; Adapter classes; Layouts"),
                   ("Swing & JDBC", "Swing controls; MVC basics; JDBC drivers, Statement, PreparedStatement"))),
    ],
    4: [
        ("CS401PC", "CS401PC", "Discrete Mathematics", 3.0, "Core", "🔢", "#EC4899", "Propositional/predicate logic, sets, relations, combinatorics, recurrences, and graph theory.",
         _mk_units(("Mathematical Logic", "Connectives; Truth tables; Normal forms; Quantifiers; Rules of inference"),
                   ("Sets, Relations & Functions", "Equivalence relations; Posets & Hasse diagrams; Bijections; Lattices"),
                   ("Algebraic Structures", "Groups, subgroups, rings, fields; Lagrange's theorem"),
                   ("Combinatorics & Recurrences", "Pigeonhole principle; Inclusion-Exclusion; Generating functions; Recurrences"),
                   ("Graph Theory", "Isomorphism; Euler/Hamiltonian paths; Planar graphs; Graph coloring"))),
        ("SM402MS", "SM402MS", "Business Economics & Financial Analysis", 3.0, "HS", "💹", "#059669", "Demand elasticity, production/cost analysis, market structures, and financial ratios.",
         _mk_units(("Intro & Demand Analysis", "Micro/macroeconomics; Law of demand; Elasticity; Demand forecasting"),
                   ("Production & Cost Analysis", "Isoquants; Returns to scale; Break-even point (BEP); Cost curves"),
                   ("Markets & Business Forms", "Perfect competition, Monopoly, Oligopoly; Pricing strategies"),
                   ("Financial Accounting", "Double-entry; Journal, Ledger, Trial Balance, Balance Sheet"),
                   ("Financial Ratio Analysis", "Liquidity, solvency & profitability ratios; Working capital management"))),
        ("CS405PC", "CS405PC", "Software Engineering", 3.0, "Core", "🧩", "#2563EB", "SDLC/Agile process models, requirements, UML design, testing strategies, and risk/SQA.",
         _mk_units(("Software Process Models", "Waterfall; Incremental; Spiral; Agile/Scrum; CMMI"),
                   ("Requirements Engineering", "Functional/non-functional specs; SRS; Elicitation & validation"),
                   ("Design & UML Modeling", "Cohesion/coupling; Architecture styles; Class, Use-case & Sequence diagrams"),
                   ("Testing Strategies", "White-box vs Black-box; Cyclomatic complexity; Unit/Integration/System tests"),
                   ("Risk & Quality Management", "RMMM plan; SQA; ISO 9000; Software reliability metrics"))),
    ],
    6: [
        ("CS601PC", "CS601PC", "Machine Learning", 3.0, "Core", "🤖", "#7C3AED", "Supervised/unsupervised learning, decision trees, SVMs, neural networks, and ensemble methods.",
         _mk_units(("Foundations & Regression", "Hypothesis space; Bias-Variance tradeoff; Gradient descent; Regularization"),
                   ("Classification & Decision Trees", "ID3/C4.5; Entropy & Information Gain; Gini; Naive Bayes; KNN"),
                   ("SVM & Neural Networks", "Max-margin hyperplanes; Kernel trick; Perceptron; Backpropagation"),
                   ("Unsupervised & Dimensionality", "K-Means; GMM/EM; Hierarchical clustering; PCA"),
                   ("Ensemble & Evaluation", "Bagging, Random Forest, Boosting (AdaBoost/XGBoost); Cross-validation"))),
        ("CS602PC", "CS602PC", "Formal Languages & Automata Theory", 3.0, "Core", "♾️", "#0891B2", "DFA/NFA, regular expressions, CFGs, PDAs, Turing machines, and decidability.",
         _mk_units(("Finite Automata", "Alphabets/strings; DFA, NFA, ε-NFA; Equivalence & minimization"),
                   ("Regular Languages", "Regular expressions; Pumping lemma; Closure properties; Arden's theorem"),
                   ("Context-Free Grammars", "Derivations; Parse trees; Ambiguity; CNF & GNF normal forms"),
                   ("Pushdown Automata", "PDA design; Acceptance by empty stack/final state; CFL pumping lemma"),
                   ("Turing Machines & Decidability", "TM design; Church-Turing thesis; Halting problem; Rice's theorem"))),
        ("CS603PC", "CS603PC", "Artificial Intelligence", 3.0, "Core", "🧠", "#2563EB", "State-space search, A*, game playing, logic inference, planning, and probabilistic reasoning.",
         _mk_units(("Intelligent Agents & Search", "PEAS; BFS/DFS/IDS; Heuristic search; Greedy Best-First; A* admissibility"),
                   ("Adversarial Search & CSPs", "Minimax; Alpha-Beta pruning; Backtracking CSP; Arc consistency"),
                   ("Knowledge Representation", "Propositional & FOL logic; Unification; Resolution refutation"),
                   ("Planning & Uncertainty", "STRIPS; Partial-order planning; Bayes nets; Exact inference"),
                   ("Learning & Applications", "Reinforcement learning basics; NLP & Expert systems overview"))),
        ("CS631PE", "CS631PE", "Full Stack Development", 3.0, "PE", "🌍", "#0D9488", "Modern HTML/CSS/JS, React SPA architecture, REST APIs, databases, and cloud deployment.",
         _mk_units(("Modern Web Fundamentals", "Semantic HTML5; Flexbox/Grid; Responsive CSS; ES6+ JavaScript"),
                   ("React & Component State", "JSX; Hooks (useState/useEffect); Routing; Forms & API integration"),
                   ("Backend REST APIs", "HTTP verbs & status codes; Django/Node APIs; JWT auth & middleware"),
                   ("Databases & ORM", "Relational vs NoSQL schemas; Migrations; Query optimization"),
                   ("Testing & Deployment", "Environment vars; CORS; CI/CD; Serverless deployment on Vercel"))),
    ],
    7: [
        ("CS701PC", "CS701PC", "Cryptography & Network Security", 3.0, "Core", "🔐", "#DC2626", "Symmetric/asymmetric ciphers, AES, RSA, hashing, digital signatures, TLS, and firewalls.",
         _mk_units(("Security Foundations & Classical Ciphers", "CIA triad; Threats; Caesar/Playfair/Hill ciphers; Feistel structure"),
                   ("Symmetric Encryption", "DES, Triple DES, AES round structure; Modes (ECB, CBC, GCM)"),
                   ("Public-Key Cryptography", "Number theory; Euler totient; RSA; Diffie-Hellman; ECC"),
                   ("Hashing & Digital Signatures", "SHA-256; HMAC; Digital Signature Standard; X.509 PKI"),
                   ("Network & System Security", "Kerberos; PGP; IPsec; SSL/TLS handshake; Firewalls & IDS"))),
        ("CS702PC", "CS702PC", "Compiler Design", 3.0, "Core", "🛠️", "#4F46E5", "Lexical analysis, LL/LR parsing, syntax-directed translation, IR, optimization, and codegen.",
         _mk_units(("Lexical Analysis", "Compiler phases; Buffering; Tokens/regex; LEX tool"),
                   ("Syntax Analysis (Parsing)", "FIRST/FOLLOW; LL(1) parser; SLR, CLR, LALR bottom-up parsers"),
                   ("Syntax-Directed Translation", "S/L-attributed grammars; Three-address code; Type checking"),
                   ("Runtime & Code Optimization", "Activation records; Peephole optimization; DAG; Common subexpressions"),
                   ("Code Generation", "Target machine model; Register allocation; Graph coloring"))),
        ("CS744PE", "CS744PE", "Cloud Computing", 3.0, "PE", "☁️", "#0284C7", "IaaS/PaaS/SaaS, virtualization, Docker/Kubernetes, cloud storage, and security.",
         _mk_units(("Cloud Fundamentals", "NIST characteristics; IaaS/PaaS/SaaS; Public/private/hybrid deployment"),
                   ("Virtualization", "Type-1/2 hypervisors; CPU/memory virtualization; Live migration"),
                   ("Cloud Platforms & Containers", "Compute/serverless; VPC; Docker; Kubernetes pods & services"),
                   ("Cloud Storage & Big Data", "Object/block storage; MapReduce; CDN; Replication & CAP theorem"),
                   ("Cloud Security & Governance", "IAM; Shared responsibility; KMS encryption; Compliance"))),
        ("CS754PE", "CS754PE", "Blockchain Technology", 3.0, "PE", "⛓️", "#7C3AED", "Cryptographic ledgers, PoW/PoS consensus, Bitcoin, Ethereum smart contracts, and Hyperledger.",
         _mk_units(("Blockchain Basics", "Distributed ledger; Merkle trees; Hash pointers; Immutability"),
                   ("Consensus Algorithms", "Byzantine Generals; PoW, PoS, PBFT, Raft; Forks"),
                   ("Bitcoin Architecture", "UTXO model; Transactions; Mining difficulty; Wallets"),
                   ("Ethereum & Smart Contracts", "EVM; Gas; Solidity basics; ERC-20/721 tokens; Reentrancy"),
                   ("Enterprise & DApps", "Hyperledger Fabric; Supply chain & healthcare use cases"))),
    ],
    8: [
        ("SM801MS", "SM801MS", "Organizational Behavior", 3.0, "HS", "🤝", "#D97706", "Individual behavior, motivation theories, leadership, teams, and organizational culture.",
         _mk_units(("Foundations of OB", "OB models; Personality traits; Perception; Values & attitudes"),
                   ("Motivation & Learning", "Maslow; Herzberg; McGregor X/Y; Expectancy theory"),
                   ("Group Dynamics & Teams", "Tuckman stages; Groupthink; Conflict resolution; Negotiation"),
                   ("Leadership & Communication", "Transformational vs transactional; Communication barriers; Power"),
                   ("Org Culture & Change", "Organizational structure; Kotter's change model; Stress management"))),
        ("CS863PE", "CS863PE", "Deep Learning", 3.0, "PE", "🧬", "#9333EA", "Deep MLPs, CNNs, RNNs/LSTMs, Transformers/attention, GANs, and regularization.",
         _mk_units(("Deep Feedforward Networks", "Activation functions; Loss landscapes; BatchNorm; Dropout; Adam"),
                   ("Convolutional Neural Networks", "Convolutions; Pooling; ResNet skip connections; Object detection"),
                   ("Sequence Models (RNN/LSTM)", "Vanishing gradients; BPTT; LSTM/GRU gates; Seq2Seq"),
                   ("Transformers & Attention", "Scaled dot-product attention; Multi-head; Positional encoding; BERT/GPT"),
                   ("Generative Models", "Autoencoders; VAEs; GANs; Diffusion overview"))),
        ("CS862PE", "CS862PE", "Distributed Systems", 3.0, "PE", "🕸️", "#0891B2", "RPC, logical clocks, leader election, distributed transactions, and consistency models.",
         _mk_units(("Foundations & Communication", "Failure models; RPC/gRPC; Publish-subscribe; Serialization"),
                   ("Time & Global States", "Lamport clocks; Vector clocks; Chandy-Lamport snapshot"),
                   ("Coordination & Consensus", "Mutual exclusion; Bully/Ring election; Paxos & Raft"),
                   ("Replication & Consistency", "Linearizability; Eventual consistency; Quorum reads/writes; CAP"),
                   ("Distributed Storage & Fault Tolerance", "Consistent hashing; 2PC/Saga; Distributed file systems"))),
    ],
}

ECE_SEMS = {
    1: [
        ("EC101MA", "MA101BS", "Matrices and Calculus", 4.0, "BS", "📐", "#0891B2", "Linear algebra, eigenvalues, calculus MVTs, partial derivatives, and multiple integrals.",
         CSE_OTHER_SEMS[1][0][8]),
        ("EC102PH", "PH102BS", "Applied Physics", 4.0, "BS", "🔬", "#7C3AED", "Quantum mechanics, semiconductors, dielectrics, fiber optics, and lasers for ECE.",
         CSE_OTHER_SEMS[2][1][8]),
        ("EC103ES", "CS103ES", "C Programming for Engineers", 3.0, "ES", "💻", "#2563EB", "Structured C programming, arrays, pointers, structures, and embedded coding basics.",
         CSE_OTHER_SEMS[1][2][8]),
    ],
    2: [
        ("EC201MA", "MA201BS", "ODE and Vector Calculus", 4.0, "BS", "📈", "#2563EB", "ODEs, Laplace transforms, divergence, curl, and vector integral theorems.",
         CSE_OTHER_SEMS[2][0][8]),
        ("EC202ES", "EC204ES", "Electronic Devices and Circuits", 3.0, "Core", "🔌", "#EA580C", "Diodes, rectifiers, BJT biasing, FET/MOSFET amplifiers, and oscillators.",
         CSE_OTHER_SEMS[2][3][8]),
        ("EC203EE", "EE104ES", "Basic Electrical Engineering", 3.0, "ES", "⚡", "#D97706", "DC/AC networks, resonance, transformers, and electrical safety.",
         CSE_OTHER_SEMS[1][3][8]),
    ],
    3: [
        ("EC301PC", "EC301PC", "Analog Circuits", 3.0, "Core", "〰️", "#0891B2", "BJT/MOSFET small-signal amplifiers, feedback, oscillators, and power amplifiers.",
         _mk_units(("Diode & BJT Amplifiers", "Hybrid-pi model; CE/CC/CB small-signal gain; Frequency response"),
                   ("MOSFET Amplifiers", "CS/CD/CG stages; Current mirrors; Active loads"),
                   ("Multistage Amplifiers", "RC coupling; Cascode; Darlington pair; Miller effect"),
                   ("Feedback Amplifiers", "Voltage/current series & shunt topologies; Bandwidth extension"),
                   ("Oscillators & Power Amps", "Barkhausen criterion; Wien bridge; Class A/B/AB efficiency"))),
        ("EC302PC", "EC302PC", "Signals and Systems", 3.0, "Core", "📶", "#2563EB", "LTI systems, Fourier series/transform, Laplace & Z-transforms, and sampling theorem.",
         _mk_units(("Signal Analysis", "Energy/power signals; Orthogonality; Impulse response; Convolution"),
                   ("Fourier Series & Transform", "Dirichlet conditions; CTFT properties; Bandwidth & modulation"),
                   ("LTI Systems & Filtering", "Magnitude/phase response; Ideal filters; Group delay"),
                   ("Sampling & Laplace Transform", "Nyquist criterion; Aliasing; ROC; Pole-zero stability"),
                   ("Z-Transform", "DTFT vs Z-transform; Properties; Difference equations"))),
        ("EC303PC", "EC303PC", "Digital Logic Design", 3.0, "Core", "🔲", "#EA580C", "Boolean minimization, K-maps, combinational blocks, flip-flops, counters, and FSMs.",
         CSE_OTHER_SEMS[3][0][8]),
        ("EC304PC", "EC304PC", "Network Analysis and Synthesis", 3.0, "Core", "🔋", "#059669", "Graph theory, Laplace transients, two-port networks, and Foster/Cauer synthesis.",
         _mk_units(("Network Topology", "Incidence matrix; Tie-set/Cut-set; Mesh & nodal analysis"),
                   ("Transient Analysis", "RL/RC/RLC natural & forced responses via Laplace"),
                   ("Two-Port Networks", "Z, Y, h, ABCD parameters; Reciprocity & symmetry"),
                   ("Resonance & Coupled Circuits", "Q-factor; Bandwidth; Dot convention; Mutual inductance"),
                   ("Network Synthesis", "Hurwitz polynomials; PR functions; Foster & Cauer forms"))),
    ],
    4: [
        ("EC401PC", "EC401PC", "Electromagnetic Fields & Transmission Lines", 3.0, "Core", "🧲", "#7C3AED", "Maxwell equations, wave propagation, Smith chart, and impedance matching.",
         _mk_units(("Electrostatics", "Coulomb, Gauss laws; Potential; Capacitance; Poisson equation"),
                   ("Magnetostatics", "Biot-Savart; Ampere's law; Lorentz force; Inductance"),
                   ("Maxwell's Equations", "Faraday law; Displacement current; Boundary conditions"),
                   ("Uniform Plane Waves", "Lossless/lossy media; Skin depth; Poynting theorem; Polarization"),
                   ("Transmission Lines", "VSWR; Reflection coeff; Smith Chart; Stub matching"))),
        ("EC402PC", "EC402PC", "Analog & Digital Communications", 3.0, "Core", "📻", "#0891B2", "AM/FM/PM modulation, PCM, ASK/FSK/PSK, QAM, and noise performance.",
         _mk_units(("Amplitude Modulation", "DSB-FC, DSB-SC, SSB, VSB; Envelope & synchronous detection"),
                   ("Angle Modulation", "FM/PM; Carson's rule; Pre-emphasis & de-emphasis"),
                   ("Pulse Modulation", "PAM/PWM/PPM; PCM quantization noise; DM & ADM"),
                   ("Digital Passband", "ASK, FSK, BPSK, QPSK, QAM; Matched filter & BER"),
                   ("Noise & Information Theory", "SNR; Shannon capacity; Entropy; Huffman coding"))),
        ("EC403PC", "EC403PC", "Linear & Digital IC Applications", 3.0, "Core", "📟", "#D97706", "Op-amp circuits, 555 timer, PLL, ADC/DAC, CMOS logic families.",
         _mk_units(("Op-Amp Basics", "Differential amp; CMRR; Slew rate; Inverting/non-inverting"),
                   ("Op-Amp Applications", "Summing, integrator, comparator, Schmitt trigger; Active filters"),
                   ("555 Timer & PLL", "Astable/monostable multivibrators; Phase-locked loop; VCO"),
                   ("Data Converters", "R-2R ladder DAC; Flash, SAR & dual-slope ADCs"),
                   ("Digital IC Families", "TTL vs CMOS; Noise margin; Fan-out; Shift registers"))),
    ],
    5: [
        ("EC501PC", "EC501PC", "Microcontrollers", 3.0, "Core", "🎛️", "#2563EB", "8051 & ARM Cortex-M architecture, addressing modes, timers, interrupts, UART/SPI/I2C.",
         _mk_units(("8051 Architecture", "Internal RAM/ROM; Registers; Pin diagram; Addressing modes"),
                   ("Instruction Set & Assembly", "Arithmetic/logic/branch instructions; Stacks & subroutines"),
                   ("Timers & Serial Comm", "Timer modes 0-3; Baud rate; UART SCON/SBUF programming"),
                   ("Interrupts & Interfacing", "Interrupt priority; LCD, keypad, ADC/DAC & stepper motor"),
                   ("ARM Cortex-M Intro", "Thumb-2 ISA; NVIC; GPIO, SPI & I2C peripherals"))),
        ("EC502PC", "EC502PC", "IoT Architectures and Protocols", 3.0, "Core", "📡", "#0D9488", "IoT reference layers, sensors/actuators, MQTT/CoAP, BLE/LoRaWAN, and cloud integration.",
         _mk_units(("IoT Foundations", "M2M vs IoT; 5-layer architecture; Edge vs Fog vs Cloud"),
                   ("Sensors & Actuators", "Transducers; ADC interfacing; Power budgeting; ESP32/RPi"),
                   ("Connectivity Protocols", "BLE, Zigbee, Wi-Fi, LoRaWAN, NB-IoT range vs power"),
                   ("Application Protocols", "MQTT pub-sub & QoS; CoAP; HTTP/REST; WebSockets"),
                   ("IoT Security & Analytics", "TLS/DTLS; Device auth; OTA updates; Dashboards"))),
        ("EC503PC", "EC503PC", "Control Systems", 3.0, "Core", "🎚️", "#EA580C", "Transfer functions, block diagrams, time/frequency response, Routh, Root Locus, and Bode.",
         _mk_units(("Modeling & Block Diagrams", "Open vs closed loop; Transfer functions; Mason's gain formula"),
                   ("Time Response Analysis", "1st/2nd order step response; Damping ratio; Steady-state error"),
                   ("Stability & Root Locus", "BIBO stability; Routh-Hurwitz criterion; Root locus rules"),
                   ("Frequency Response", "Bode plots; Gain/phase margins; Nyquist stability criterion"),
                   ("State-Space & PID", "State matrices; Controllability/observability; P/PI/PID tuning"))),
        ("SM504MS", "SM504MS", "Business Economics & Financial Analysis", 3.0, "HS", "💹", "#059669", "Demand elasticity, production costs, markets, accounting, and ratio analysis.",
         CSE_OTHER_SEMS[4][1][8]),
    ],
    6: [
        ("EC601PC", "EC601PC", "Antennas and Wave Propagation", 3.0, "Core", "📶", "#0891B2", "Radiation patterns, dipoles, arrays, horn/microstrip antennas, and ionospheric propagation.",
         _mk_units(("Antenna Parameters", "Directivity, gain, beamwidth, ERP, radiation resistance"),
                   ("Dipoles & Arrays", "Half-wave dipole; Monopole; Broadside & end-fire arrays"),
                   ("Aperture & Broadband", "Horn, parabolic reflector, Yagi-Uda, helical antennas"),
                   ("Microstrip Antennas", "Patch geometry; Feeding techniques; Bandwidth limits"),
                   ("Wave Propagation", "Ground wave; Sky wave MUF/skip distance; Space wave LOS"))),
        ("EC602PC", "EC602PC", "Digital Signal Processing", 3.0, "Core", "🔊", "#7C3AED", "DFT/FFT, IIR/FIR digital filter design, quantization noise, and DSP processors.",
         _mk_units(("Discrete-Time Systems", "Convolution sum; Difference equations; ROC stability"),
                   ("DFT & FFT", "Properties; Radix-2 DIT/DIF FFT butterfly; Complexity O(N log N)"),
                   ("IIR Filter Design", "Butterworth & Chebyshev; Impulse invariance; Bilinear transform"),
                   ("FIR Filter Design", "Linear phase; Windowing (Hamming, Hanning, Kaiser); Structures"),
                   ("Multirate & DSP Arch", "Decimation/interpolation; MAC unit; Harvard architecture"))),
        ("EC603PC", "EC603PC", "CMOS VLSI Design", 3.0, "Core", "🔬", "#2563EB", "MOS physics, CMOS inverter, stick diagrams, pass-transistor logic, and SRAM/DRAM.",
         _mk_units(("MOS Technology & Fabrication", "IC processing; Lithography; n-well CMOS; Threshold voltage"),
                   ("MOS Electrical Properties", "Id-Vds equations; Latch-up; Body effect; Channel modulation"),
                   ("CMOS Circuit Design", "Inverter VTC; Noise margins; Stick diagrams & lambda rules"),
                   ("Subsystem Design", "Dynamic/domino logic; Adders; Shifters; Multipliers"),
                   ("Memories & Testing", "6T SRAM, 1T DRAM; Stuck-at faults; DFT & Scan chain"))),
    ],
    7: [
        ("EC701PC", "EC701PC", "Microwave & Optical Communications", 3.0, "Core", "🛰️", "#4F46E5", "Waveguides, klystron/magnetron, optical fibers, LEDs/lasers, and WDM links.",
         _mk_units(("Waveguides & Components", "TE/TM modes; Cutoff freq; Magic tee; Circulator; Isolator"),
                   ("Microwave Tubes & Solid State", "Reflex klystron; Magnetron; TWT; Gunn diode"),
                   ("Microwave Measurements", "Slotted line; VSWR meter; S-parameters; VNA"),
                   ("Optical Fibers & Sources", "Step/graded index; Attenuation; Dispersion; LED vs Laser diode"),
                   ("Detectors & Optical Links", "PIN & APD photodiodes; Power/rise-time budget; WDM"))),
    ],
    8: [
        ("EC801PE", "EC801PE", "Wireless & 5G Communications", 3.0, "PE", "📱", "#059669", "Cellular reuse, fading channels, OFDM, MIMO, and 5G NR architecture.",
         _mk_units(("Cellular Fundamentals", "Frequency reuse; Handoff; Co-channel interference; Erlang"),
                   ("Multipath Fading", "Path loss; Rayleigh/Rician fading; Coherence bandwidth"),
                   ("Diversity & Equalization", "Rake receiver; Spatial/frequency diversity; Adaptive EQ"),
                   ("OFDM & MIMO", "Cyclic prefix; Subcarriers; Spatial multiplexing; Beamforming"),
                   ("5G NR Architecture", "eMBB/URLLC/mMTC; Massive MIMO; mmWave; Network slicing"))),
    ],
}

OTHER_BRANCH_SUBJECTS = {
    "CSM": {
        1: [CSE_OTHER_SEMS[1][0], CSE_OTHER_SEMS[1][2]],
        3: [CSE_OTHER_SEMS[3][1], CSE_OTHER_SEMS[3][2], CSE_OTHER_SEMS[3][4]],
        4: [CSE_OTHER_SEMS[4][0], CSE_OTHER_SEMS[4][2], CSE_OTHER_SEMS[6][2]],
        5: [
            ("CM501PC", "CM501PC", "Machine Learning", 3.0, "Core", "🤖", "#7C3AED", "Supervised/unsupervised ML, SVMs, neural networks, and ensemble methods.", CSE_OTHER_SEMS[6][0][8]),
            ("CM502PC", "CM502PC", "Design & Analysis of Algorithms", 3.0, "Core", "🔁", "#0284C7", "Asymptotic complexity, greedy, DP, backtracking, and NP-Completeness.", CSE_SEM5_SUBJECTS[1]["units"]),
            ("CM503PC", "CM503PC", "Computer Networks", 3.0, "Core", "🌐", "#2563EB", "OSI/TCP-IP, routing, transport layer, and application protocols.", CSE_SEM5_SUBJECTS[0]["units"]),
            ("CM504PE", "CM504PE", "Natural Language Processing", 3.0, "PE", "💬", "#0D9488", "Tokenization, n-grams, HMM/POS tagging, embeddings, and Transformers.",
             _mk_units(("Text Preprocessing", "Tokenization; Stemming/lemmatization; Regex; Edit distance"),
                       ("Language Models", "N-grams; Smoothing; Perplexity; TF-IDF"),
                       ("Sequence Labeling", "POS tagging; HMM; Viterbi; CRF"),
                       ("Word Embeddings", "Word2Vec; GloVe; Contextual embeddings"),
                       ("Modern NLP", "Attention; BERT/GPT; Summarization & QA"))),
        ],
        6: [CSE_OTHER_SEMS[8][1], CSE_OTHER_SEMS[6][1]],
    },
    "CSD": {
        1: [CSE_OTHER_SEMS[1][0], CSE_OTHER_SEMS[1][2]],
        3: [CSE_OTHER_SEMS[3][1], CSE_OTHER_SEMS[3][2], CSE_OTHER_SEMS[3][4]],
        4: [CSE_OTHER_SEMS[4][0], CSE_OTHER_SEMS[4][2]],
        5: [
            ("CD501PC", "CD501PC", "Data Analytics & Visualization", 3.0, "Core", "📊", "#059669", "EDA, statistical modeling, regression, clustering, and storytelling dashboards.", CSE_SEM5_SUBJECTS[2]["units"]),
            ("CD502PC", "CD502PC", "Database Management Systems", 3.0, "Core", "🗄️", "#6D28D9", "ER modeling, SQL, normalization, transactions, and B+ tree indexing.", CSE_SEM5_SUBJECTS[4]["units"]),
            ("CD503PC", "CD503PC", "Big Data Technologies", 3.0, "Core", "🐘", "#D97706", "Hadoop HDFS, MapReduce, Hive, Pig, Apache Spark, and Kafka streaming.",
             _mk_units(("Big Data & Hadoop", "5 Vs; HDFS architecture; NameNode/DataNode; Replication"),
                       ("MapReduce", "Map/Shuffle/Reduce phases; Combiners; Partitioners"),
                       ("NoSQL & Hive", "CAP theorem; Key-value/document/column stores; HiveQL"),
                       ("Apache Spark", "RDDs; Lazy evaluation; DataFrames; Spark SQL"),
                       ("Streaming & Governance", "Spark Streaming; Kafka topics; Data lineage & privacy"))),
            ("CD504PC", "CD504PC", "Machine Learning", 3.0, "Core", "🤖", "#7C3AED", "Regression, trees, SVM, clustering, and model evaluation.", CSE_OTHER_SEMS[6][0][8]),
        ],
    },
    "IT": {
        1: [CSE_OTHER_SEMS[1][0], CSE_OTHER_SEMS[1][2]],
        3: [CSE_OTHER_SEMS[3][1], CSE_OTHER_SEMS[3][0], CSE_OTHER_SEMS[3][4]],
        4: [CSE_OTHER_SEMS[4][0], CSE_OTHER_SEMS[4][2]],
        5: [
            ("IT501PC", "IT501PC", "Computer Networks", 3.0, "Core", "🌐", "#2563EB", "OSI/TCP-IP, subnetting, routing, TCP/UDP, and HTTP/DNS.", CSE_SEM5_SUBJECTS[0]["units"]),
            ("IT502PC", "IT502PC", "Web Technologies", 3.0, "Core", "🕸️", "#D97706", "HTML5, CSS3, JavaScript, DOM, React, REST APIs, and security.", CSE_OTHER_SEMS[6][3][8]),
            ("IT503PC", "IT503PC", "Algorithm Design & Analysis", 3.0, "Core", "🔁", "#0284C7", "Complexity, divide & conquer, greedy, DP, and NP-Completeness.", CSE_SEM5_SUBJECTS[1]["units"]),
            ("IT504PC", "IT504PC", "DevOps & Cloud", 3.0, "Core", "∞", "#4F46E5", "Git, Jenkins, Docker, IaC, CI/CD, and cloud observability.", CSE_SEM5_SUBJECTS[3]["units"]),
        ],
    },
    "EEE": {
        1: [CSE_OTHER_SEMS[1][0], CSE_OTHER_SEMS[1][3]],
        3: [
            ("EE301PC", "EE301PC", "Electrical Machines - I", 3.0, "Core", "⚙️", "#EA580C", "Transformers, DC generators, DC motors, testing, and speed control.",
             _mk_units(("DC Generators", "EMF equation; Armature reaction; Commutation; Characteristics"),
                       ("DC Motors", "Torque equation; Starters; Ward-Leonard speed control"),
                       ("Testing of DC Machines", "Swinburne, Hopkinson & Field tests; Losses"),
                       ("Single-Phase Transformers", "Equivalent circuit; OC/SC tests; Sumpner test; Voltage regulation"),
                       ("Three-Phase Transformers", "Star/Delta connections; Scott connection; Parallel operation"))),
            ("EE302PC", "EE302PC", "Power Systems - I", 3.0, "Core", "🔌", "#D97706", "Thermal/hydro/nuclear generation, transmission line parameters, and cables.",
             _mk_units(("Generation", "Thermal, hydro, nuclear & solar power plants; Load curves"),
                       ("Distribution Systems", "AC/DC radial & ring main; Voltage drop; Kelvin's law"),
                       ("Air Insulated Substations", "Busbar arrangements; Gas insulated substations; Layout"),
                       ("Line Parameters", "Inductance/capacitance of bundled 3-phase lines; GMD/GMR"),
                       ("Underground Cables & Insulators", "Pin/suspension insulators; String efficiency; Cable grading"))),
        ],
        5: [
            ("EE501PC", "EE501PC", "Power Electronics", 3.0, "Core", "⚡", "#EA580C", "SCR/IGBT/MOSFET devices, controlled rectifiers, choppers, inverters, and cycloconverters.",
             _mk_units(("Power Semiconductors", "SCR, GTO, MOSFET, IGBT; Snubber & gate drive"),
                       ("Phase Controlled Rectifiers", "Single/3-phase half & full converters; Freewheeling diode"),
                       ("DC-DC Choppers", "Buck, Boost, Buck-Boost; Duty cycle; Continuous/discontinuous"),
                       ("DC-AC Inverters", "1-phase/3-phase VSI; 120°/180° modes; PWM harmonics"),
                       ("AC Voltage Controllers", "TRIAC control; Step-up/down cycloconverters"))),
            ("EE502PC", "EE502PC", "Control Systems", 3.0, "Core", "🎚️", "#0891B2", "Block diagrams, time/frequency response, Root Locus, Bode, and PID.", ECE_SEMS[5][2][8]),
            ("EE503PC", "EE503PC", "Power Systems - II", 3.0, "Core", "🗼", "#059669", "Transmission performance, transients, travelling waves, and fault analysis.",
             _mk_units(("Performance of Lines", "Short, medium (π/T), long lines; ABCD; Ferranti effect"),
                       ("Travelling Waves", "Surge impedance; Reflection & refraction; Bewley lattice"),
                       ("Overvoltage Protection", "Lightning arresters; Insulation coordination; Neutral grounding"),
                       ("Symmetrical Faults", "Per-unit system; Z-bus; Reactance diagrams"),
                       ("Unsymmetrical Faults", "Symmetrical components; LG, LL, LLG faults"))),
        ],
    },
    "MECH": {
        1: [CSE_OTHER_SEMS[1][0], CSE_OTHER_SEMS[1][2]],
        3: [
            ("ME301PC", "ME301PC", "Thermodynamics", 3.0, "Core", "🔥", "#DC2626", "Laws of thermodynamics, entropy, ideal gas mixtures, Rankine, and gas power cycles.",
             _mk_units(("Basic Concepts & 1st Law", "Open/closed systems; Zeroth law; SFEE; Enthalpy"),
                       ("Second Law & Entropy", "Kelvin-Planck; Clausius; Carnot cycle; Entropy inequality"),
                       ("Pure Substances & Steam", "Phase diagrams; Steam tables; Dryness fraction; Mollier chart"),
                       ("Gas Power Cycles", "Otto, Diesel, Dual & Brayton cycles; Air-standard efficiency"),
                       ("Mixtures & Psychrometry", "Dalton's law; Relative humidity; Psychrometric chart"))),
            ("ME302PC", "ME302PC", "Mechanics of Solids", 3.0, "Core", "🔩", "#475569", "Stress/strain, shear force & bending moment diagrams, torsion, and columns.",
             _mk_units(("Simple Stresses & Strains", "Hooke's law; Poisson's ratio; Thermal stresses; Elastic constants"),
                       ("SFD & BMD", "Point/UDL/UVL loads; Cantilever & simply supported beams"),
                       ("Flexural & Shear Stresses", "Bending equation M/I = σ/y; Shear stress distribution"),
                       ("Principal Stresses", "Mohr's circle; Theories of failure; Strain energy"),
                       ("Torsion & Columns", "Shaft torque T/J = τ/r; Euler & Rankine buckling"))),
        ],
        5: [
            ("ME501PC", "ME501PC", "Dynamics of Machinery", 3.0, "Core", "⚙️", "#475569", "Gyroscopes, clutches, brakes, flywheels, governors, and balancing.",
             _mk_units(("Precession & Gyroscope", "Angular momentum; Naval ship, aero & bike stability"),
                       ("Clutches & Brakes", "Single/multi-plate; Cone clutch; Shoe, band & disc brakes"),
                       ("Flywheels & Turning Moment", "Fluctuation of energy; Coefficient of speed fluctuation"),
                       ("Governors", "Watt, Porter, Proell & Hartnell governors; Isochronism"),
                       ("Balancing & Vibrations", "Rotating/reciprocating masses; Critical speed; Damping"))),
            ("ME502PC", "ME502PC", "CAD/CAM", 3.0, "Core", "📐", "#2563EB", "Geometric modeling, 2D/3D transforms, CNC part programming, and CIM.",
             _mk_units(("CAD Fundamentals", "Graphics standards; Wireframe, surface & solid modeling"),
                       ("Geometric Transformations", "Translation, scaling, rotation matrices; Bezier & B-spline"),
                       ("NC/CNC Programming", "G-codes & M-codes; Interpolation; Turning/milling cycles"),
                       ("Group Technology & CAPP", "Part families; Opitz coding; Variant/generative CAPP"),
                       ("FMS & CIM", "Automated material handling; Robotics; Industry 4.0"))),
            ("ME503PC", "ME503PC", "Thermal Engineering - II", 3.0, "Core", "🌡️", "#EA580C", "Boilers, Rankine modifications, steam nozzles, turbines, and condensers.",
             _mk_units(("Steam Boilers & Cycles", "Reheat & regenerative Rankine; High-pressure boilers"),
                       ("Steam Nozzles", "Convergent-divergent; Critical pressure ratio; Supersaturated flow"),
                       ("Impulse Turbines", "Velocity triangles; Blading efficiency; Compounding"),
                       ("Reaction Turbines", "Degree of reaction; Parsons 50% reaction; Governing"),
                       ("Condensers & Gas Turbines", "Vacuum efficiency; Intercooling; Jet propulsion"))),
        ],
    },
    "CIVIL": {
        1: [CSE_OTHER_SEMS[1][0], CSE_OTHER_SEMS[1][2]],
        3: [
            ("CE301PC", "CE301PC", "Strength of Materials - I", 3.0, "Core", "🧱", "#92400E", "Stress-strain, SFD/BMD, bending/shear stress, deflections, and principal stresses.",
             [
                 (1, "Simple Stresses & Strains", "Hooke's law; Elastic constants; Composite bars; Thermal stress", ["Hooke's Law", "Thermal Stress"]),
                 (2, "SFD & BMD", "Beams under point, UDL, UVL loads; Point of contraflexure", ["SFD", "BMD", "Contraflexure"]),
                 (3, "Flexural & Shear Stresses", "Pure bending; Neutral axis; Section modulus; Shear distribution", ["Neutral Axis", "Section Modulus"]),
                 (4, "Deflection of Beams", "Double integration; Macaulay's method; Moment-area method", ["Macaulay's Method", "Deflection"]),
                 (5, "Principal Stresses", "Mohr's circle; Oblique planes; Failure theories", ["Mohr's Circle", "Principal Plane"]),
             ]),
            ("CE302PC", "CE302PC", "Fluid Mechanics", 3.0, "Core", "💧", "#0284C7", "Fluid properties, hydrostatics, Bernoulli theorem, pipe flow losses, and boundary layers.",
             _mk_units(("Fluid Properties & Pressure", "Viscosity; Surface tension; Manometers; Buoyancy"),
                       ("Fluid Kinematics", "Streamlines; Continuity equation; Velocity potential; Vorticity"),
                       ("Fluid Dynamics", "Euler & Bernoulli equations; Venturimeter; Orificemeter"),
                       ("Flow Through Pipes", "Reynolds number; Hagen-Poiseuille; Darcy-Weisbach; Minor losses"),
                       ("Boundary Layer & Drag", "Laminar/turbulent layers; Separation; Lift & drag"))),
        ],
        5: [
            ("CE501PC", "CE501PC", "Structural Analysis - II", 3.0, "Core", "🌉", "#92400E", "Three/two-hinged arches, cables, slope-deflection, moment distribution, and matrix stiffness.",
             _mk_units(("Arches & Cables", "Three-hinged parabolic arches; Horizontal thrust; Suspension cables"),
                       ("Slope-Deflection Method", "Continuous beams; Sway & non-sway portal frames"),
                       ("Moment Distribution", "Hardy Cross; Stiffness & carry-over factors; Frames"),
                       ("Kani's Method", "Rotation factors; Multi-story frame analysis"),
                       ("Matrix Methods", "Flexibility & stiffness matrices for beams/trusses"))),
            ("CE502PC", "CE502PC", "Geotechnical Engineering", 3.0, "Core", "⛰️", "#475569", "Phase relations, soil classification, permeability, consolidation, and shear strength.",
             _mk_units(("Index Properties & Classification", "Void ratio; Porosity; Atterberg limits; IS soil classification"),
                       ("Permeability & Seepage", "Darcy's law; Constant/falling head; Flow nets; Quick sand"),
                       ("Compaction & Stress Distribution", "Proctor test; OMC/MDD; Boussinesq & Westergaard"),
                       ("Consolidation", "Terzaghi 1D theory; Cv; Settlement calculations"),
                       ("Shear Strength", "Mohr-Coulomb; Direct shear, Triaxial, UCC & Vane shear tests"))),
            ("CE503PC", "CE503PC", "Transportation Engineering", 3.0, "Core", "🛣️", "#059669", "Highway geometric design, traffic engineering, pavement materials, and flexible/rigid design.",
             _mk_units(("Highway Planning & Alignment", "IRC specs; Macadam/road history; Reconnaissance survey"),
                       ("Geometric Design", "Sight distance (SSD/OSD); Super-elevation; Transition curves"),
                       ("Traffic Engineering", "PCU; Spot speed; O-D surveys; Signal timing (Webster)"),
                       ("Pavement Materials", "Aggregate crushing/LA abrasion; Bitumen penetration/ductility"),
                       ("Pavement Design", "IRC 37 flexible CBR method; Westergaard rigid slabs"))),
        ],
    },
}


def _generate_subject_mcqs(subject_name: str, units: list):
    """
    Generates authentic, syllabus-anchored MCQs directly from the subject's
    real JNTU R22 5 units so every single subject across all branches/semesters
    has an immediately working, accurate Active Quiz & Subject Exam.
    """
    mcqs = []
    # Pair each unit with real distractors drawn from the other units of the SAME subject
    for idx, (u_num, u_title, u_topics, u_keys) in enumerate(units):
        other_titles = [u[1] for j, u in enumerate(units) if j != idx]
        other_keys = [
            (u[3][0] if u[3] else u[1]) for j, u in enumerate(units) if j != idx
        ]
        primary_key = u_keys[0] if u_keys else u_title
        topic_snippet = u_topics.split(";")[0].strip()

        # Question 1: Concept -> Unit mapping
        opts1 = [u_title] + other_titles[:3]
        while len(opts1) < 4:
            opts1.append(f"Miscellaneous {subject_name} Module {len(opts1)}")
        correct_idx1 = idx % 4
        opts1[0], opts1[correct_idx1] = opts1[correct_idx1], opts1[0]
        letter1 = ["A", "B", "C", "D"][correct_idx1]
        mcqs.append(
            (
                u_num,
                f"In {subject_name} (JNTU R22), which unit covers '{topic_snippet}'?",
                opts1[0],
                opts1[1],
                opts1[2],
                opts1[3],
                letter1,
                f"'{topic_snippet}' is a core syllabus topic of Unit {u_num}: {u_title}. Key subtopics include: {u_topics}",
            )
        )

        # Question 2: Core keyword identification
        if u_num <= 2 or u_num == 4:
            opts2 = [primary_key] + other_keys[:3]
            while len(opts2) < 4:
                opts2.append("None of the above")
            correct_idx2 = (idx + 1) % 4
            opts2[0], opts2[correct_idx2] = opts2[correct_idx2], opts2[0]
            letter2 = ["A", "B", "C", "D"][correct_idx2]
            mcqs.append(
                (
                    u_num,
                    f"Which concept belongs directly to Unit {u_num} ({u_title}) of {subject_name}?",
                    opts2[0],
                    opts2[1],
                    opts2[2],
                    opts2[3],
                    letter2,
                    f"Unit {u_num} ({u_title}) focuses on {u_topics}. Therefore '{primary_key}' belongs here.",
                )
            )
    return mcqs


def _generate_subject_descriptive(subject_name: str, units: list):
    desc = []
    for u_num, u_title, u_topics, u_keys in (units[0], units[min(2, len(units) - 1)]):
        model = (
            f"For JNTU R22 {subject_name} — Unit {u_num} ({u_title}): "
            f"Start by defining the core objective of {u_title}. Then systematically cover: {u_topics}. "
            f"Illustrate with a neat labeled block diagram / equation / worked example, "
            f"and conclude with 2-3 practical engineering advantages and applications."
        )
        desc.append(
            (
                u_num,
                f"Explain the core concepts and engineering applications covered under {u_title} in {subject_name}.",
                model,
                u_keys[:4] if u_keys else [u_title],
                10,
            )
        )
    return desc


def _generate_subject_qb(subject_name: str, units: list):
    qb = []
    tags = ["Repeated", "High Yield", "Important"]
    for i, (u_num, u_title, u_topics, _) in enumerate(units[:3]):
        qb.append(
            (
                u_num,
                f"Summarize the key concepts and methods of {u_title} in {subject_name}.",
                f"Unit {u_num} ({u_title}) covers: {u_topics}. Write crisp definitions, step-by-step derivations/diagrams, and compare key techniques in tabular form for full marks.",
                "10 Marks" if i != 1 else "5 Marks",
                tags[i % len(tags)],
            )
        )
    return qb


def _upsert_subject_bundle(branch, semester, spec, order_idx, is_cs5_deep=False):
    if isinstance(spec, dict):
        code = spec["code"]
        ref_code = spec["r22_ref_code"]
        name = spec["name"]
        credits = spec["credits"]
        stype = spec["subject_type"]
        icon = spec["icon"]
        color = spec["accent_color"]
        desc = spec["description"]
        textbooks = spec["textbooks"]
        units = spec["units"]
        mcqs = spec["mcqs"]
        descriptive = spec["descriptive"]
        qb = spec["question_bank"]
    else:
        code, ref_code, name, credits, stype, icon, color, desc, units = spec
        textbooks = [
            f"JNTU Hyderabad R22 Prescribed Textbook for {name}",
            "Standard Reference Edition — University Library",
        ]
        mcqs = _generate_subject_mcqs(name, units)
        descriptive = _generate_subject_descriptive(name, units)
        qb = _generate_subject_qb(name, units)

    subject, _ = Subject.objects.update_or_create(
        branch=branch,
        semester=semester,
        code=code,
        defaults={
            "r22_ref_code": ref_code,
            "name": name,
            "credits": credits,
            "subject_type": stype,
            "icon": icon,
            "accent_color": color,
            "description": desc,
            "textbooks": textbooks,
            "is_active": True,
            "order": order_idx,
        },
    )

    for u_num, u_title, u_topics, u_keys in units:
        SyllabusUnit.objects.update_or_create(
            subject=subject,
            unit_number=u_num,
            defaults={
                "title": u_title,
                "topics": u_topics,
                "key_concepts": u_keys,
            },
        )

    # Question Bank items
    if not subject.question_bank.exists():
        QuestionBankItem.objects.bulk_create(
            [
                QuestionBankItem(
                    subject=subject,
                    unit_number=u_num,
                    question_text=qt,
                    short_summary_answer=ans,
                    marks_weight=mw,
                    frequency_tag=ft,
                    order=i,
                )
                for i, (u_num, qt, ans, mw, ft) in enumerate(qb)
            ]
        )

    # Active Quizzes & Full Subject-wise Examination
    if not subject.quizzes.exists():
        if is_cs5_deep:
            # Quiz 1: Units 1-2 Sprint
            u12 = [m for m in mcqs if m[0] in (1, 2)]
            q1 = Quiz.objects.create(
                subject=subject,
                title=f"{name} — Units I & II Quick Quiz",
                quiz_type="quiz",
                unit_number=1,
                description="Fast active-recall MCQ sprint covering Units I & II of the JNTU R22 syllabus with instant AI answer summaries.",
                duration_minutes=10,
                difficulty="Easy",
                passing_percentage=40,
            )
            Question.objects.bulk_create(
                [
                    Question(
                        quiz=q1, subject=subject, unit_number=m[0],
                        question_text=m[1], option_a=m[2], option_b=m[3],
                        option_c=m[4], option_d=m[5], correct_option=m[6],
                        explanation=m[7], marks=1, difficulty="Easy", order=i,
                    )
                    for i, m in enumerate(u12)
                ]
            )

            # Quiz 2: Units 3-5 Mastery
            u35 = [m for m in mcqs if m[0] in (3, 4, 5)]
            q2 = Quiz.objects.create(
                subject=subject,
                title=f"{name} — Units III–V Mastery Quiz",
                quiz_type="quiz",
                unit_number=3,
                description="High-yield exam prep quiz spanning Units III, IV, and V with AI-generated concept summaries and weak-unit diagnostics.",
                duration_minutes=15,
                difficulty="Medium",
                passing_percentage=40,
            )
            Question.objects.bulk_create(
                [
                    Question(
                        quiz=q2, subject=subject, unit_number=m[0],
                        question_text=m[1], option_a=m[2], option_b=m[3],
                        option_c=m[4], option_d=m[5], correct_option=m[6],
                        explanation=m[7], marks=1, difficulty="Medium", order=i,
                    )
                    for i, m in enumerate(u35)
                ]
            )

            # Full Subject-wise R22 Examination (Part A MCQs + Part B Descriptive AI-Graded!)
            exam = Quiz.objects.create(
                subject=subject,
                title=f"{name} — Full R22 Model Examination",
                quiz_type="exam",
                unit_number=None,
                description="Complete subject-wise R22 simulation: Part A (Objective MCQs across Units I–V) + Part B (Descriptive long answers evaluated & summarized by Gemini AI).",
                duration_minutes=45,
                difficulty="Hard",
                passing_percentage=40,
            )
            Question.objects.bulk_create(
                [
                    Question(
                        quiz=exam, subject=subject, unit_number=m[0],
                        question_text=m[1], option_a=m[2], option_b=m[3],
                        option_c=m[4], option_d=m[5], correct_option=m[6],
                        explanation=m[7], marks=1, difficulty="Medium", order=i,
                    )
                    for i, m in enumerate(mcqs[:8])
                ]
            )
            DescriptiveQuestion.objects.bulk_create(
                [
                    DescriptiveQuestion(
                        quiz=exam, subject=subject, unit_number=d[0],
                        question_text=d[1], model_answer=d[2],
                        key_points=d[3], marks=d[4], order=i,
                    )
                    for i, d in enumerate(descriptive)
                ]
            )
        else:
            q1 = Quiz.objects.create(
                subject=subject,
                title=f"{name} — Active Concept Quiz",
                quiz_type="quiz",
                unit_number=None,
                description=f"JNTU R22 syllabus-aligned active quiz for {name} with instant AI-summarized answers.",
                duration_minutes=12,
                difficulty="Medium",
                passing_percentage=40,
            )
            Question.objects.bulk_create(
                [
                    Question(
                        quiz=q1, subject=subject, unit_number=m[0],
                        question_text=m[1], option_a=m[2], option_b=m[3],
                        option_c=m[4], option_d=m[5], correct_option=m[6],
                        explanation=m[7], marks=1, difficulty="Medium", order=i,
                    )
                    for i, m in enumerate(mcqs)
                ]
            )

            exam = Quiz.objects.create(
                subject=subject,
                title=f"{name} — Subject Model Exam",
                quiz_type="exam",
                unit_number=None,
                description=f"Part A objective MCQs + Part B descriptive exam questions for {name}, graded & summarized by AI.",
                duration_minutes=30,
                difficulty="Hard",
                passing_percentage=40,
            )
            Question.objects.bulk_create(
                [
                    Question(
                        quiz=exam, subject=subject, unit_number=m[0],
                        question_text=m[1], option_a=m[2], option_b=m[3],
                        option_c=m[4], option_d=m[5], correct_option=m[6],
                        explanation=m[7], marks=1, difficulty="Medium", order=i,
                    )
                    for i, m in enumerate(mcqs[:5])
                ]
            )
            DescriptiveQuestion.objects.bulk_create(
                [
                    DescriptiveQuestion(
                        quiz=exam, subject=subject, unit_number=d[0],
                        question_text=d[1], model_answer=d[2],
                        key_points=d[3], marks=d[4], order=i,
                    )
                    for i, d in enumerate(descriptive)
                ]
            )

    return subject


def _seed_demo_attempts():
    """Seeds sample historical attempts under `demo-gnitc` so Dashboard analytics look rich immediately."""
    demo, _ = StudentProfile.objects.get_or_create(
        student_key="demo-gnitc",
        defaults={
            "name": "Aarav Reddy (Sample)",
            "roll_no": "22WJ1A0501",
            "college_code": "GNITC",
            "branch_code": "CSE",
            "semester_number": 5,
        },
    )
    if demo.attempts.exists():
        return 0

    targets = [
        ("22PC0CS14", "quiz", 0.83, 9, 410),
        ("22PC0CS13", "quiz", 0.67, 7, 520),
        ("22PE0CS03", "quiz", 0.90, 5, 380),
        ("22PC0CS15", "quiz", 0.78, 3, 440),
        ("22PC0CS17", "exam", 0.74, 2, 1180),
        ("22PC0CS16", "quiz", 0.60, 1, 490),
    ]
    created = 0
    now = timezone.now()
    for code, qtype, ratio, days_ago, duration_s in targets:
        subj = Subject.objects.filter(branch__code="CSE", semester__number=5, code=code).first()
        if not subj:
            continue
        quiz = subj.quizzes.filter(quiz_type=qtype).first()
        if not quiz:
            continue
        mcqs = list(quiz.questions.all())
        descs = list(quiz.descriptive_questions.all())
        mcq_max = sum(q.marks for q in mcqs)
        desc_max = sum(d.marks for d in descs)

        mcq_correct_target = max(1, round(len(mcqs) * ratio))
        mcq_score = 0.0
        unit_stats = {}
        answers_to_create = []
        for idx, q in enumerate(mcqs):
            is_ok = idx < mcq_correct_target
            selected = q.correct_option if is_ok else ("B" if q.correct_option != "B" else "A")
            awarded = float(q.marks) if is_ok else 0.0
            mcq_score += awarded
            us = unit_stats.setdefault(q.unit_number, [0.0, 0.0])
            us[0] += awarded
            us[1] += q.marks
            answers_to_create.append(
                dict(
                    question=q,
                    question_kind="mcq",
                    unit_number=q.unit_number,
                    question_text_snapshot=q.question_text,
                    selected_option=selected,
                    correct_option_snapshot=q.correct_option,
                    is_correct=is_ok,
                    marks_awarded=awarded,
                    max_marks=float(q.marks),
                    ai_feedback=("Correct! " if is_ok else f"Correct answer is {q.correct_option}. ") + q.explanation,
                )
            )

        desc_score = 0.0
        for d in descs:
            awarded = round(d.marks * ratio * 2) / 2.0
            desc_score += awarded
            us = unit_stats.setdefault(d.unit_number, [0.0, 0.0])
            us[0] += awarded
            us[1] += d.marks
            answers_to_create.append(
                dict(
                    descriptive_question=d,
                    question_kind="descriptive",
                    unit_number=d.unit_number,
                    question_text_snapshot=d.question_text,
                    written_answer=f"Sample answer covering {', '.join((d.key_points or [])[:3])}.",
                    is_correct=awarded >= d.marks * 0.6,
                    marks_awarded=awarded,
                    max_marks=float(d.marks),
                    ai_feedback=f"Good structured response covering key R22 rubric points.\n\nAI Summarized Ideal Answer:\n{d.model_answer}",
                )
            )

        total_score = round(mcq_score + desc_score, 2)
        max_score = round(mcq_max + desc_max, 2)
        pct = round((total_score / max_score * 100.0) if max_score else 0.0, 1)
        grade, gp, _ = compute_r22_grade(pct)
        unit_titles = {u.unit_number: u.title for u in subj.units.all()}
        unit_breakdown = [
            {
                "unit_number": u,
                "unit_title": unit_titles.get(u, f"Unit {u}"),
                "scored": sc,
                "max": mx,
                "percentage": round((sc / mx * 100.0) if mx else 0.0, 1),
                "status": "Strong" if (sc / mx) >= 0.75 else ("Developing" if (sc / mx) >= 0.5 else "Needs Focus"),
            }
            for u, (sc, mx) in sorted(unit_stats.items())
        ]

        att = QuizAttempt.objects.create(
            student=demo,
            quiz=quiz,
            subject=subj,
            college_code="GNITC",
            branch_code="CSE",
            semester_number=5,
            attempt_type=qtype,
            mcq_score=mcq_score,
            mcq_max=mcq_max,
            descriptive_score=desc_score,
            descriptive_max=desc_max,
            total_score=total_score,
            max_score=max_score,
            percentage=pct,
            grade=grade,
            grade_points=gp,
            passed=pct >= 40.0,
            time_taken_seconds=duration_s,
            ai_provider="local_smart",
            ai_summary={
                "provider": "local_smart",
                "provider_label": "Sample Demo AI Summary (Set GEMINI_API_KEY for live Gemini AI)",
                "executive_summary": f"Solid performance in {subj.name} at {pct}% (Grade {grade}). Review weak units below to reach O/A+ readiness.",
                "strengths": [f"Unit {ub['unit_number']} ({ub['unit_title']}): {ub['percentage']}%" for ub in unit_breakdown if ub["percentage"] >= 70][:2] or ["Consistent pacing"],
                "weak_topics": [f"Unit {ub['unit_number']}: {ub['unit_title']}" for ub in unit_breakdown if ub["percentage"] < 70][:2] or ["Keep revising high-yield numericals"],
                "study_plan": [
                    f"Revise {subj.name} high-yield Question Bank summaries.",
                    "Attempt the Full R22 Model Examination to practice Part B descriptive answers.",
                ],
                "key_takeaways": [f"{subj.code} follows JNTU R22 5-unit syllabus structure."],
                "unit_breakdown": unit_breakdown,
            },
        )
        QuizAttempt.objects.filter(id=att.id).update(submitted_at=now - timedelta(days=days_ago))
        AttemptAnswer.objects.bulk_create([AttemptAnswer(attempt=att, **a) for a in answers_to_create])
        created += 1
    return created


@transaction.atomic
def seed_all():
    college_objs = {}
    for code, name, loc, desc, icon, order in COLLEGES:
        c, _ = College.objects.update_or_create(
            code=code,
            defaults={"name": name, "location": loc, "description": desc, "icon": icon, "order": order, "is_active": True},
        )
        college_objs[code] = c

    branch_objs = {}
    for code, name, sdesc, icon, color, order in BRANCHES:
        b, _ = Branch.objects.update_or_create(
            code=code,
            defaults={"name": name, "short_desc": sdesc, "icon": icon, "accent_color": color, "order": order},
        )
        b.colleges.set(college_objs.values())
        branch_objs[code] = b

    sem_objs = {}
    for num, ylabel, label, r22_tag, color_key in SEMESTERS:
        s, _ = Semester.objects.update_or_create(
            number=num,
            defaults={"year_label": ylabel, "label": label, "r22_tag": r22_tag, "color_key": color_key},
        )
        sem_objs[num] = s

    # 1) CSE Semester 5 — EXACT Screenshot 4 match with deep hand-crafted content
    cse_branch = branch_objs["CSE"]
    for idx, spec in enumerate(CSE_SEM5_SUBJECTS):
        _upsert_subject_bundle(cse_branch, sem_objs[5], spec, idx, is_cs5_deep=True)

    # 2) CSE Semesters 1-4 & 6-8
    for sem_num, specs in CSE_OTHER_SEMS.items():
        for idx, spec in enumerate(specs):
            _upsert_subject_bundle(cse_branch, sem_objs[sem_num], spec, idx)

    # 3) ECE Semesters 1-8
    ece_branch = branch_objs["ECE"]
    for sem_num, specs in ECE_SEMS.items():
        for idx, spec in enumerate(specs):
            _upsert_subject_bundle(ece_branch, sem_objs[sem_num], spec, idx)

    # 4) Other Engineering Branches: CSM, CSD, IT, EEE, MECH, CIVIL
    for b_code, sem_dict in OTHER_BRANCH_SUBJECTS.items():
        br = branch_objs[b_code]
        for sem_num, specs in sem_dict.items():
            for idx, spec in enumerate(specs):
                _upsert_subject_bundle(br, sem_objs[sem_num], spec, idx)

    demo_created = _seed_demo_attempts()

    return {
        "colleges": College.objects.count(),
        "branches": Branch.objects.count(),
        "semesters": Semester.objects.count(),
        "subjects": Subject.objects.count(),
        "quizzes": Quiz.objects.count(),
        "mcqs": Question.objects.count(),
        "descriptive": DescriptiveQuestion.objects.count(),
        "demo_attempts_created": demo_created,
    }
