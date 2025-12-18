
# AI Bank Chatbot - Complete End-to-End Process

## Overview

```bash
../odoo-19.0-enterprise/odoo-19.0/odoo-bin -c ./odoo.conf
```

This document explains how the AI bank chatbot processes user queries and provides responses, from the moment a user types a question to when they receive an answer.

## System Architecture

```mermaid
graph TB
    User[👤 User] -->|Types question| Chat[💬 Chat Interface]
    Chat -->|Sends query| AIAgent[🤖 AI Agent]
    AIAgent -->|Detects intent| IntentRouter{Intent Router}
    
    IntentRouter -->|Information Query| RAG[📚 RAG System]
    IntentRouter -->|Interest/Action| Tools[🛠️ AI Tools]
    
    RAG -->|1. Generate embedding| EmbedAPI[Embedding API]
    EmbedAPI -->|Vector| VectorSearch[🔍 Vector Search]
    VectorSearch -->|Query embeddings| EmbedDB[(Embedding DB)]
    EmbedDB -->|Top 5 chunks| Context[📄 Context]
    
    Context -->|Knowledge| LLM[🧠 LLM Gemini]
    Tools -->|Execute| ToolExec[Tool Execution]
    
    ToolExec -->|create_lead| LeadTool[Create Lead Tool]
    ToolExec -->|search_loans| SearchLoanTool[Search Loans Tool]
    ToolExec -->|search_cards| SearchCardTool[Search Cards Tool]
    ToolExec -->|create_loan_app| LoanAppTool[Create Loan App Tool]
    
    LeadTool -->|Creates| CRM[(CRM Lead)]
    SearchLoanTool -->|Queries| BankLoanDB[(Bank Loan DB)]
    SearchCardTool -->|Queries| BankCardDB[(Bank Card DB)]
    LoanAppTool -->|Creates| BankLoanDB
    
    LLM -->|Generates response| Response[📝 Response]
    Response -->|Displays| Chat
    
    style User fill:#e1f5ff
    style AIAgent fill:#fff4e1
    style RAG fill:#e8f5e9
    style Tools fill:#fce4ec
    style LLM fill:#f3e5f5
    style Response fill:#e0f2f1
```

## Completed Code Components

### 1. **Embedding System** ✅

#### Files Modified/Created:
- `ai_bank_chatbot/models/bank_loan.py`
- `ai_bank_chatbot/models/bank_card.py`

#### What It Does:
Automatically creates and updates embeddings when bank data changes.

**Code Flow:**
```python
# When loan/card is created, updated, or deleted
User creates/updates loan → _trigger_ai_sync() → 
_generate_bank_knowledge_content() → 
Updates bank_data_snapshot.txt → 
Triggers embedding generation → 
Chunks text → 
Sends to LLM API → 
Stores vectors in PostgreSQL
```

**Example:**
```python
# bank_loan.py
@api.model_create_multi
def create(self, vals_list):
    records = super().create(vals_list)
    self._trigger_ai_sync()  # ← Triggers embedding update
    return records

@api.model
def _generate_bank_knowledge_content(self):
    """Generates markdown snapshot of all loans and cards"""
    content = ["# Bank Knowledge Base\n"]
    
    # Add all loans
    loans = self.env['bank.loan'].search([])
    for loan in loans:
        content.append(f"- **{loan.loan_intent} Loan**")
        content.append(f"  - Interest Rate: {loan.loan_int_rate}%")
        content.append(f"  - Max Amount: {loan.loan_amnt}")
    
    # Add all cards
    cards = self.env['bank.card'].search([])
    for card in cards:
        content.append(f"- **{card.card_name} ({card.card_type})**")
        content.append(f"  - Fees: {card.fees}")
        content.append(f"  - Features: {card.features}")
    
    return "\n".join(content)
```

### 2. **Lead Creation System** ✅

#### Files Modified/Created:
- `ai_bank_chatbot/models/bank_loan.py` - Added `_ai_create_lead()` method
- `ai_bank_chatbot/data/ir_actions_server_tools.xml` - Added lead tool
- `ai_bank_chatbot/data/ai_topic.xml` - Updated instructions

#### What It Does:
When user shows interest, collects only Name, Phone, Email (not full loan details).

**Code Flow:**
```python
# bank_loan.py
@api.model
def _ai_create_lead(self, name, phone, email=None, interest_type=None):
    """Creates a CRM lead when user shows interest"""
    if 'crm.lead' in self.env:
        lead = self.env['crm.lead'].sudo().create({
            'name': f'Bank Interest: {name}',
            'contact_name': name,
            'phone': phone,
            'email_from': email or False,
            'description': f"""Lead Source: Odoo Ask AI Agent
Customer Name: {name}
Email: {email or 'Not provided'}
Phone: {phone}
User Request: Expressed interest in {interest_type or 'bank services'}""",
            'type': 'opportunity',
        })
        return f"Thank you! Your interest has been recorded. Our team will contact you at {phone} shortly. Reference: Lead #{lead.id}"
```

### 3. **AI Tools Configuration** ✅

#### Created 4 AI Tools:

**Tool 1: Create Lead** (Priority #1)
```xml
<record id="ir_actions_server_ai_create_lead" model="ir.actions.server">
    <field name="name">AI Bank Chatbot: Create Lead</field>
    <field name="code">ai['result'] = record.sudo()._ai_create_lead(name, phone, email, interest_type)</field>
    <field name="ai_tool_description">
        Use when customer expresses INTEREST or INTENT.
        Collect only Name, Phone, Email.
    </field>
    <field name="ai_tool_schema">
        {
            "properties": {
                "name": {"type": "string"},
                "phone": {"type": "string"},
                "email": {"type": "string"},
                "interest_type": {"type": "string"}
            },
            "required": ["name", "phone"]
        }
    </field>
</record>
```

**Tool 2: Search Loans**
```python
@api.model
def _ai_search_loans(self, loan_intent=None):
    """Search for loan information"""
    domain = []
    if loan_intent:
        domain.append(('loan_intent', 'ilike', loan_intent))
    
    loans = self.search(domain)
    result = []
    for loan in loans:
        result.append({
            'loan_intent': loan.loan_intent,
            'interest_rate': loan.loan_int_rate,
            'required_documents': loan.required_documents,
        })
    return json.dumps(result)
```

**Tool 3: Search Cards**
```python
@api.model
def _ai_search_cards(self, card_type=None, features=None, bank_name=None, max_fees=None):
    """Search for bank cards"""
    domain = []
    if card_type:
        domain.append(('card_type', 'ilike', card_type))
    if features:
        domain.append(('features', 'ilike', features))
    if bank_name:
        domain.append(('bank_name', 'ilike', bank_name))
    
    cards = self.search(domain)
    result = []
    for card in cards:
        result.append({
            'name': card.card_name,
            'type': card.card_type,
            'features': card.features,
            'fees': card.fees,
        })
    return json.dumps(result)
```

**Tool 4: Create Loan Application**
```python
@api.model
def _ai_create_loan_application(self, person_education, person_age, loan_intent, person_income, loan_amnt):
    """Create full loan application"""
    self.create({
        'person_education': person_education,
        'person_age': person_age,
        'loan_intent': loan_intent,
        'person_income': person_income,
        'loan_amnt': loan_amnt,
    })
    return "Loan application created successfully."
```

### 4. **AI Topic Instructions** ✅

Updated to prioritize lead creation:

```xml
<field name="instructions">
# Role & Identity
You are the **Odoo Bank AI Assistant**.

# Flow (Lead Creation - PRIORITY)
When user expresses **interest** or **intent**:
1. **Create a Lead FIRST** - Do NOT ask for loan application details
2. Collect ONLY: Name (required), Phone (required), Email (optional)
3. Use the `create_lead` tool
4. Inform user that representative will contact them

**Interest Keywords**: "I want", "I'm interested", "I need", "Can I get"

# Flow (Loan Information)
1. Check Knowledge Base first
2. If unclear, use `search_loans` tool
3. Provide information from results

# Flow (Card Information)
1. Check Knowledge Base first
2. If needed, use `search_cards` tool
3. Present matching cards

# Constraints
- NEVER ask for Age, Education, Income when user shows interest
- Only collect Name, Phone, Email for lead creation
</field>
```

## End-to-End Query Processing Flow

### Scenario 1: Information Query

**User**: "What is the interest rate for home loans?"

```mermaid
sequenceDiagram
    participant U as User
    participant C as Chat UI
    participant A as AI Agent
    participant E as Embedding API
    participant V as Vector DB
    participant L as LLM (Gemini)
    
    U->>C: "What is the interest rate for home loans?"
    C->>A: Send query
    A->>A: Detect intent: Information Query
    A->>E: Generate query embedding
    E-->>A: Vector [0.123, 0.456, ...]
    A->>V: Search similar chunks
    V-->>A: Top 5 chunks:<br/>1. "Home Loan: 7.5% interest"<br/>2. "Max amount: 5,000,000"<br/>3. "Requirements: ..."
    A->>L: Prompt + Context + Query
    L-->>A: "The interest rate for Home Loans is 7.5%"
    A->>C: Display response
    C->>U: Shows answer
```

**Process:**
1. User types question
2. AI Agent receives query
3. Detects this is an information request (not interest/action)
4. **RAG Process Starts:**
   - Generates embedding vector for the query
   - Searches PostgreSQL vector database
   - Finds top 5 most similar chunks from `bank_data_snapshot.txt`
   - Passes chunks as context to LLM
5. LLM generates response using the context
6. Response displayed to user

### Scenario 2: Interest/Lead Creation

**User**: "I want to take a medical loan"

```mermaid
sequenceDiagram
    participant U as User
    participant C as Chat UI
    participant A as AI Agent
    participant T as create_lead Tool
    participant D as Database
    
    U->>C: "I want to take a medical loan"
    C->>A: Send query
    A->>A: Detect intent: INTEREST<br/>(keyword: "I want")
    A->>U: "Great! Please provide:<br/>1. Your name<br/>2. Phone number<br/>3. Email (optional)"
    U->>A: "John Doe, 01712345678, john@example.com"
    A->>A: Extract: name, phone, email
    A->>T: create_lead(name="John Doe",<br/>phone="01712345678",<br/>email="john@example.com",<br/>interest_type="Medical Loan")
    T->>D: Create CRM Lead
    D-->>T: Lead #123 created
    T-->>A: "Thank you! Lead #123 created"
    A->>U: "Your interest has been recorded.<br/>Our team will contact you at 01712345678"
```

**Process:**
1. User expresses interest
2. AI detects keywords: "I want"
3. **Does NOT use RAG** - Uses Tool instead
4. Asks for Name, Phone, Email (NOT loan details)
5. User provides information
6. AI calls `create_lead` tool
7. Tool creates CRM lead in database
8. Returns confirmation to user

### Scenario 3: Search Query

**User**: "Show me all credit cards"

```mermaid
sequenceDiagram
    participant U as User
    participant A as AI Agent
    participant T as search_cards Tool
    participant D as Database
    participant L as LLM
    
    U->>A: "Show me all credit cards"
    A->>A: Detect intent: Search Query
    A->>T: search_cards(card_type="Credit")
    T->>D: SELECT * FROM bank_card<br/>WHERE card_type ILIKE '%Credit%'
    D-->>T: [Card1, Card2, Card3]
    T-->>A: JSON results
    A->>L: Format results for user
    L-->>A: Formatted response
    A->>U: "Here are the available credit cards:<br/>1. Dhaka Bank Credit Card<br/>   - Fees: 1000 BDT<br/>   - Features: Cashback, Rewards<br/>2. ..."
```

**Process:**
1. User asks for specific search
2. AI detects this needs database query
3. Calls `search_cards` tool
4. Tool queries `bank.card` model
5. Returns JSON results
6. LLM formats results nicely
7. Displays to user

## Complete Data Flow Diagram

```mermaid
graph LR
    subgraph "User Input"
        Q[User Query]
    end
    
    subgraph "Intent Detection"
        Q --> ID{Intent?}
        ID -->|Information| INFO[Information Query]
        ID -->|Interest| INT[Interest/Action]
        ID -->|Search| SEARCH[Search Query]
    end
    
    subgraph "Information Path - RAG"
        INFO --> EMB[Generate Embedding]
        EMB --> VS[Vector Search]
        VS --> KB[(Knowledge Base<br/>Embeddings)]
        KB --> CTX[Context Chunks]
        CTX --> LLM1[LLM + Context]
        LLM1 --> R1[Response]
    end
    
    subgraph "Interest Path - Lead Creation"
        INT --> ASK[Ask: Name, Phone, Email]
        ASK --> LEAD[create_lead Tool]
        LEAD --> CRM[(CRM Database)]
        CRM --> R2[Confirmation]
    end
    
    subgraph "Search Path - Tools"
        SEARCH --> TOOL{Which Tool?}
        TOOL -->|Loans| SL[search_loans]
        TOOL -->|Cards| SC[search_cards]
        SL --> DB1[(Bank Loan DB)]
        SC --> DB2[(Bank Card DB)]
        DB1 --> JSON1[JSON Results]
        DB2 --> JSON2[JSON Results]
        JSON1 --> LLM2[LLM Format]
        JSON2 --> LLM2
        LLM2 --> R3[Formatted Response]
    end
    
    R1 --> OUT[Display to User]
    R2 --> OUT
    R3 --> OUT
    
    style INFO fill:#e8f5e9
    style INT fill:#fce4ec
    style SEARCH fill:#fff4e1
    style LLM1 fill:#f3e5f5
    style LLM2 fill:#f3e5f5
```

## Key Technologies Used

### 1. **RAG (Retrieval Augmented Generation)**
- **Purpose**: Provide accurate, up-to-date information
- **How**: Searches embeddings, passes context to LLM
- **Advantage**: AI doesn't hallucinate, uses real data

### 2. **Vector Embeddings**
- **Model**: text-embedding-004 (Google)
- **Storage**: PostgreSQL with pgvector extension
- **Dimension**: 1536
- **Index**: IVFFlat for fast similarity search

### 3. **LLM**
- **Model**: Gemini 2.0 Flash
- **Provider**: Google AI
- **Use**: Generate responses, format results, understand intent

### 4. **Tools (Function Calling)**
- **Purpose**: Execute actions in Odoo
- **Types**: create_lead, search_loans, search_cards, create_loan_application
- **Schema**: JSON schema defines parameters

## Summary of Completed Work

| Component | Status | Description |
|-----------|--------|-------------|
| **Embedding System** | ✅ Complete | Auto-syncs when data changes |
| **Lead Creation** | ✅ Complete | Collects Name, Phone, Email only |
| **Search Tools** | ✅ Complete | Query loans and cards |
| **AI Topic Config** | ✅ Complete | Prioritizes lead creation |
| **RAG Pipeline** | ✅ Complete | Uses embeddings for answers |
| **Verification Script** | ✅ Complete | `verify_embeddings.py` |
| **Documentation** | ✅ Complete | Implementation plan, walkthrough |

## What Happens Next

**After Server Restart:**
1. User: "I want a medical loan"
2. AI: Asks for Name, Phone, Email
3. User: Provides details
4. AI: Creates lead in CRM
5. User: Gets confirmation with reference number

**The system is ready to use!** Just needs server restart to load the new code.
