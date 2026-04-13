# Project Overview

**Investiva** is a multi-agent enterprise-grade SaaS financial planning platform.

Project featuring:
- **Multi-agent collaboration**: 5 specialized AI agents working together via orchestration
- **Serverless architecture**: Lambda, Aurora Serverless v2, App Runner, API Gateway, SQS
- **Cost-optimized vector storage**: S3 Vectors
- **Real-time financial analysis**: Portfolio management, retirement projections, market research
- **Production-grade practices**: Observability, guardrails, security, monitoring
- **Full-stack application**: NextJS React frontend with Clerk authentication

Technology Stack
- **Languages**: Python, TypeScript
- **Framework**: FastAPI, Next.js, OpenAI Agents SDK
- **Container**: Docker
- **Infrastructure**: Terraform
- **Compute**: Lambda, App Runner
- **AI/ML**: SageMaker, AWS Bedrock
- **Storage**: S3 Vectors, Aurora
- **API**: API Gateway

# Directory Structure

```
investiva/
├── deployment/              # Step-by-step deployment guides (START HERE)
│   ├── 1_permissions.md
│   ├── 2_sagemaker.md
│   ├── 3_ingest.md
│   ├── 4_researcher.md
│   ├── 5_database.md
│   ├── 6_agents.md
│   ├── 7_frontend.md
│
├── backend/             # Agent code and Lambda functions
│   ├── planner/         # Orchestrator agent
│   ├── tagger/          # Instrument classification agent
│   ├── reporter/        # Portfolio analysis agent
│   ├── charter/         # Visualization agent
│   ├── retirement/      # Retirement projection agent
│   ├── researcher/      # Market research agent (App Runner)
│   ├── ingest/          # Document ingestion Lambda
│   ├── database/        # Shared database library
│   └── api/             # FastAPI backend for frontend
│
├── frontend/            # NextJS React application
│   ├── pages/
│   ├── components/
│   └── lib/
│
├── terraform/           # Infrastructure as Code
│   ├── 2_sagemaker/     # SageMaker embedding endpoint
│   ├── 3_ingestion/     # S3 Vectors and ingest Lambda
│   ├── 4_researcher/    # App Runner research service
│   ├── 5_database/      # Aurora Serverless v2
│   ├── 6_agents/        # Multi-agent Lambda functions
│   ├── 7_frontend/      # CloudFront, S3, API Gateway
│
└── scripts/             # Deployment and local development scripts
    ├── deploy.py        # Frontend deployment
    ├── run_local.py     # Local development
    └── destroy.py       # Cleanup script
```

# Deployment Architecture

```mermaid
graph LR
    Dev[fa:fa-laptop Developer]
    GH[fa:fa-code-branch GitHub Repo]
    TF[fa:fa-cog Terraform]
    AWS[fa:fa-cloud AWS]
    
    Dev -->|Push| GH
    Dev -->|Run| TF
    TF -->|Deploy| AWS
    
    subgraph AWS Infrastructure
        S3[S3 State]
        Resources[All Resources]
    end
    
    TF -.->|State| S3
    TF -->|Create| Resources
```
# Deployment Instructions
[1_permissions.md](deployment/1_permissions.md) \
[2_sagemaker.md](deployment/2_sagemaker.md) \
[3_ingest.md](deployment/3_ingest.md) \
[4_researcher.md](deployment/4_researcher.md) \
[5_database.md](deployment/5_database.md) \
[6_agents.md](deployment/6_agents.md) \
[7_frontend.md](deployment/7_frontend.md)

# Investiva System Architecture

Investiva platform uses a modern serverless architecture on AWS, combining AI services with cost-effective infrastructure:

```mermaid
graph TB
    %% API Gateway
    APIGW[fa:fa-shield-alt API Gateway<br/>REST API<br/>API Key Auth]
    
    %% Backend Services
    Lambda[fa:fa-bolt Lambda<br/>investiva-ingest<br/>Document Processing]
    AppRunner[fa:fa-server App Runner<br/>investiva-researcher<br/>AI Agent Service]
    
    %% Scheduler Components
    EventBridge[fa:fa-clock EventBridge<br/>Scheduler<br/>Every 2 Hours]
    SchedulerLambda[fa:fa-bolt Lambda<br/>investiva-scheduler<br/>Trigger Research]
    
    %% AI Services
    SageMaker[fa:fa-brain SageMaker<br/>Embedding Model<br/>all-MiniLM-L6-v2]
    Bedrock[fa:fa-robot AWS Bedrock<br/>OSS 120B Model<br/>us-west-2]
    
    %% Data Storage
    S3Vectors[fa:fa-database S3 Vectors<br/>Vector Storage<br/>]
    ECR[fa:fa-archive ECR<br/>Docker Registry<br/>Researcher Images]
    
    %% Connections
    AppRunner -->|Store Research| APIGW
    AppRunner -->|Generate| Bedrock
    APIGW -->|Invoke| Lambda
    
    EventBridge -->|Every 2hrs| SchedulerLambda
    SchedulerLambda -->|Call /research/auto| AppRunner
    
    Lambda -->|Get Embeddings| SageMaker
    Lambda -->|Store Vectors| S3Vectors
    
    AppRunner -.->|Pull Image| ECR
    
    %% Styling
    classDef aws fill:#FF9900,stroke:#232F3E,stroke-width:2px,color:#fff
    classDef ai fill:#10B981,stroke:#047857,stroke-width:2px,color:#fff
    classDef storage fill:#3B82F6,stroke:#1E40AF,stroke-width:2px,color:#fff
    classDef highlight fill:#90EE90,stroke:#228B22,stroke-width:3px,color:#000
    classDef scheduler fill:#9333EA,stroke:#6B21A8,stroke-width:2px,color:#fff
    
    class APIGW,Lambda,AppRunner,SageMaker,ECR,SchedulerLambda aws
    class Bedrock ai
    class S3Vectors storage
    class S3Vectors highlight
    class EventBridge scheduler
```

## Component Details

### 1. **S3 Vectors**
- **Purpose**: Native vector storage in S3
- **Features**: 
  - Sub-second similarity search
  - Automatic optimization
  - No minimum charges
  - Strongly consistent writes
- **Cost**: ~$30/month (vs ~$300/month for OpenSearch)
- **Scale**: Millions of vectors per index

### 2. **API Gateway**
- **Type**: REST API
- **Auth**: API Key authentication
- **Endpoints**: `/ingest` (POST)
- **Purpose**: Secure access to Lambda functions

### 3. **Lambda Functions**
- **investiva-ingest**: Processes documents and stores embeddings
  - Runtime: Python 3.12
  - Memory: 512MB
  - Timeout: 30 seconds
- **investiva-scheduler**: Triggers automated research
  - Runtime: Python 3.11
  - Memory: 128MB
  - Timeout: 150 seconds

### 4. **App Runner**
- **Service**: investiva-researcher
- **Purpose**: Hosts the AI research agent
- **Resources**: 1 vCPU, 2GB RAM
- **Features**: Auto-scaling, HTTPS endpoint

### 5. **SageMaker Serverless**
- **Model**: sentence-transformers/all-MiniLM-L6-v2
- **Purpose**: Generate 384-dimensional embeddings
- **Memory**: 3GB
- **Concurrency**: 10 max

### 6. **EventBridge Scheduler**
- **Rule**: investiva-research-schedule
- **Schedule**: Every 2 hours
- **Target**: investiva-scheduler Lambda
- **Purpose**: Automated research generation

### 7. **AWS Bedrock**
- **Provider**: AWS Bedrock
- **Model**: OpenAI OSS 120B (open-weight model)
- **Region**: us-west-2 (model only available here)
- **Purpose**: Research generation and analysis
- **Features**: 128K context window, cross-region access

## Data Flow

1. **Manual Research Flow**:
   ```
   User → App Runner → Bedrock (generate) → API Gateway → Lambda → S3 Vectors
   ```

2. **Automated Research Flow**:
   ```
   EventBridge (every 2hrs) → Lambda Scheduler → App Runner → Bedrock → API Gateway → Lambda → S3 Vectors
   ```

3. **Direct Ingest Flow**:
   ```
   User → API Gateway → Lambda → SageMaker (embed) → S3 Vectors
   ```

4. **Search Flow** (future):
   ```
   User → API Gateway → Lambda → S3 Vectors (similarity search)
   ```

## Security Features

- **API Gateway**: API key authentication
- **IAM Roles**: Least privilege access
- **S3 Vectors**: Always private (no public access)
- **App Runner**: HTTPS by default
- **Secrets**: Environment variables for API keys

# Investiva Agent Architecture

## Agent Collaboration Overview

```mermaid
graph TB
    User[User Request] -->|Portfolio Analysis| Planner[Financial Planner<br/>Orchestrator Agent]
    
    Planner -->|Check Instruments| Tagger[InstrumentTagger<br/>Agent]
    Tagger -->|Classify Assets| DB[(Database)]
    
    Planner -->|Generate Analysis| Reporter[Report Writer<br/>Agent]
    Reporter -->|Markdown Reports| DB
    
    Planner -->|Create Visualizations| Charter[Chart Maker<br/>Agent]
    Charter -->|JSON Chart Data| DB
    
    Planner -->|Project Future| Retirement[Retirement Specialist<br/>Agent]
    Retirement -->|Income Projections| DB
    
    DB -->|Results| Response[Complete Analysis<br/>Report]
    
    Planner -->|Retrieve Context| Vectors[(S3 Vectors<br/>Knowledge Base)]
    
    Schedule[EventBridge<br/>Every 2 Hours] -->|Trigger| Researcher[Researcher<br/>Agent]
    Researcher -->|Store Insights| Vectors
    Researcher -->|Web Research| Browser[Web Browser<br/>MCP Server]
    
    style Planner fill:#FFD700,stroke:#333,stroke-width:3px
    style Researcher fill:#87CEEB
    style Schedule fill:#9333EA
    style Tagger fill:#98FB98
    style Reporter fill:#DDA0DD
    style Charter fill:#F0E68C
    style Retirement fill:#FFB6C1
```

## Agent Responsibilities

### Financial Planner (Orchestrator)
**Role**: Master coordinator that manages the entire analysis workflow
- Receives user requests for portfolio analysis
- Identifies missing instrument data and delegates to InstrumentTagger
- Coordinates all specialized agents
- Retrieves relevant context from S3 Vectors knowledge base
- Compiles final analysis from all agent outputs
- Updates job status throughout the process

### InstrumentTagger
**Role**: Automatically populate reference data for financial instruments
- Classifies instruments by asset class (equity, fixed income, etc.)
- Determines regional allocation (North America, Europe, Asia, etc.)
- Identifies sector exposure (technology, healthcare, financials, etc.)
- Uses Structured Outputs for consistent data format
- Future: Will integrate with Polygon API for real-time market data

### Researcher (Independent Agent)
**Role**: Autonomously gather market intelligence and investment insights
- Runs independently on EventBridge schedule (every 2 hours)
- Not orchestrated by Financial Planner - operates autonomously
- Browses financial websites for latest market trends
- Analyzes company news and earnings reports
- Researches economic indicators and market conditions
- Generates investment insights and recommendations
- Continuously populates S3 Vectors knowledge base
- Knowledge is later retrieved by Financial Planner for context

### Report Writer
**Role**: Generate comprehensive portfolio analysis narratives
- Analyzes portfolio composition and diversification
- Evaluates risk exposure and asset allocation
- Generates executive summaries in markdown format
- Creates detailed analysis sections
- Provides actionable recommendations
- Writes in clear, professional financial language

### Chart Maker
**Role**: Transform portfolio data into visual insights
- Calculates allocation percentages across dimensions
- Creates pie charts for asset class distribution
- Generates bar charts for regional exposure
- Produces sector allocation visualizations
- Formats data for Recharts components
- Ensures all percentages sum to 100%

### Retirement Specialist
**Role**: Project long-term financial outcomes
- Calculates projected retirement income
- Runs Monte Carlo simulations for probability analysis
- Factors in years until retirement and target income
- Creates projection charts showing income over time
- Analyzes portfolio sustainability
- Provides recommendations for retirement readiness

## Agent Communication Flow

```mermaid
sequenceDiagram
    participant S as EventBridge Schedule
    participant Re as Researcher
    participant V as S3 Vectors
    participant U as User
    participant P as Financial Planner
    participant T as InstrumentTagger
    participant Rw as Report Writer
    participant C as Chart Maker
    participant Rt as Retirement Specialist
    participant DB as Database
    
    Note over S,Re: Independent Research Flow (Every 2 Hours)
    S->>Re: Trigger scheduled research
    Re->>V: Store market insights
    
    Note over U,DB: User-Triggered Analysis Flow
    U->>P: Request Portfolio Analysis
    P->>DB: Check for missing instrument data
    
    alt Missing Instrument Data
        P->>T: Tag unknown instruments
        T->>DB: Store classifications
    end
    
    P->>V: Retrieve relevant research
    Note right of P: Uses research previously<br/>stored by Researcher
    
    par Parallel Analysis
        P->>Rw: Generate portfolio report
        Rw->>DB: Save analysis
    and
        P->>C: Create visualizations
        C->>DB: Save chart data
    and
        P->>Rt: Calculate projections
        Rt->>DB: Save retirement analysis
    end
    
    P->>DB: Compile all results
    P->>U: Return complete analysis
```

## Data Flow

```mermaid
graph LR
    subgraph Input
        Portfolio[Portfolio Data]
        Instruments[Instrument Symbols]
        Goals[Retirement Goals]
    end
    
    subgraph Processing
        Analysis[Analysis Engine]
        Knowledge[Knowledge Base]
        Market[Market Data]
    end
    
    subgraph Output
        Report[Written Report]
        Charts[Visualizations]
        Projections[Retirement Projections]
        Recommendations[Action Items]
    end
    
    Portfolio --> Analysis
    Instruments --> Analysis
    Goals --> Analysis
    
    Knowledge --> Analysis
    Market --> Analysis
    
    Analysis --> Report
    Analysis --> Charts
    Analysis --> Projections
    Analysis --> Recommendations
```

## Agent Capabilities Matrix

| Agent | AI Model | Primary Function | Output Format | Execution Time |
|-------|----------|------------------|---------------|----------------|
| Financial Planner | Claude 4 Sonnet | Orchestration & Coordination | Job Status | 2-3 minutes |
| InstrumentTagger | Claude 4 Sonnet | Asset Classification | Structured JSON | 5-10 seconds |
| Researcher | Claude 4 Sonnet | Market Intelligence | Markdown Articles | 30-60 seconds |
| Report Writer | Claude 4 Sonnet | Portfolio Narrative | Markdown Report | 20-30 seconds |
| Chart Maker | Claude 4 Sonnet | Data Visualization | Recharts JSON | 10-15 seconds |
| Retirement Specialist | Claude 4 Sonnet | Future Projections | Analysis + Charts | 20-30 seconds |

## Knowledge Integration

The agents leverage two primary knowledge sources:

### S3 Vectors Knowledge Base
- Historical research and market insights
- Company analysis and earnings reports
- Economic indicators and trends
- Investment strategies and recommendations
- Continuously updated by the Researcher agent

### Database Reference Data
- Instrument classifications and allocations
- User portfolios and preferences
- Historical reports and analyses
- Cached calculations and projections

## Agent Collaboration Patterns

### 1. Data Enrichment Pattern
```
Unknown Instrument → InstrumentTagger → Enriched Data → Other Agents
```

### 2. Independent Research Pattern
```
EventBridge (Every 2hrs) → Researcher → S3 Vectors → Knowledge Base Growth
```

### 3. Knowledge Integration Pattern
```
Financial Planner → Retrieve from S3 Vectors → Contextual Analysis
```

### 4. Parallel Processing Pattern
```
Financial Planner → [Report Writer, Chart Maker, Retirement] → Compiled Results
```

### 5. Continuous Learning Pattern
```
Researcher (Autonomous) → Accumulating Knowledge → Better Analysis Over Time
```

## Key Design Principles

1. **Specialization**: Each agent has a focused responsibility
2. **Orchestration**: Financial Planner coordinates but doesn't micromanage
3. **Parallel Execution**: Independent agents run simultaneously for speed
4. **Knowledge Sharing**: S3 Vectors enables collective intelligence
5. **Graceful Degradation**: System works even if some agents fail
6. **Incremental Enhancement**: New agents can be added without disrupting existing ones

## Future Agent Enhancements

### Planned Agents
- **Tax Optimizer**: Analyze tax implications and strategies
- **Rebalancer**: Suggest portfolio rebalancing actions
- **Risk Analyzer**: Deep dive into portfolio risk metrics

### Planned Capabilities
- Real-time market data integration (Polygon API)
- Options strategy analysis
- International market coverage
- ESG (Environmental, Social, Governance) scoring