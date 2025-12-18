# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, models, _
import json

class BankLoan(models.Model):
    _inherit = 'bank.loan'

    # -------------------------------------------------------------------------
    # AUTOMATED SYNC LOGIC
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self._trigger_ai_sync()
        return records

    def write(self, vals):
        result = super().write(vals)
        self._trigger_ai_sync()
        return result

    def unlink(self):
        result = super().unlink()
        self._trigger_ai_sync()
        return result

    @api.model
    def _trigger_ai_sync(self):
        """
        Triggers the update of the Bank Knowledge Base for all agents that have it.
        This ensures embeddings are always up-to-date with live data.
        """
        # Find all sources that are meant to hold this data
        # We identify them by name "bank_data_snapshot.txt"
        sources = self.env['ai.agent.source'].search([
            ('name', '=', 'bank_data_snapshot.txt')
        ])
        
        if not sources:
            return
            
        # Generate content once
        content = self._generate_bank_knowledge_content()
        
        # Update all found sources
        for source in sources:
            source.attachment_id.write({
                'raw': content,
                'index_content': content, 
            })
            source.write({'status': 'processing'}) # Trigger re-indexing

    @api.model
    def _generate_bank_knowledge_content(self):
        """Generates the text content for the knowledge base."""
        content = ["# Bank Knowledge Base\n"]
        content.append("## Available Loans\n")
        loans = self.env['bank.loan'].search([])
        for loan in loans:
            content.append(f"- **{loan.loan_intent} Loan**")
            content.append(f"  - Interest Rate: {loan.loan_int_rate}%")
            content.append(f"  - Max Amount: {loan.loan_amnt}")
            content.append(f"  - Requirements: {loan.required_documents or 'None'}")
            content.append("")

        content.append("## Available Cards\n")
        cards = self.env['bank.card'].search([])
        for card in cards:
            content.append(f"- **{card.card_name} ({card.card_type})**")
            content.append(f"  - Bank: {card.bank_name}")
            content.append(f"  - Fees: {card.fees}")
            content.append(f"  - Features: {card.features}")
            content.append(f"  - Limits: {card.limits}")
            content.append("")
            
        return "\n".join(content)

    # -------------------------------------------------------------------------
    # AI TOOLS
    # -------------------------------------------------------------------------
    @api.model
    def _ai_create_lead(self, name, phone, email=None, interest_type=None):
        """
        AI Tool to create a lead when user shows interest in a service.
        This should be used BEFORE creating a full loan application.
        """
        # Create lead in CRM if module is installed
        if 'crm.lead' in self.env:
            lead_vals = {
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
            }
            lead = self.env['crm.lead'].sudo().create(lead_vals)
            return f"Thank you! Your interest has been recorded. Our team will contact you at {phone} shortly. Reference: Lead #{lead.id}"
        else:
            # Fallback: Create a loan record with minimal info
            loan_vals = {
                'required_documents': f"""Lead Information:
Name: {name}
Phone: {phone}
Email: {email or 'Not provided'}
Interest: {interest_type or 'General inquiry'}
Source: AI Chatbot
Status: Pending contact""",
                'loan_intent': interest_type or 'Pending',
            }
            loan = self.create(loan_vals)
            return f"Thank you! Your interest has been recorded. Our team will contact you at {phone} shortly. Reference: #{loan.id}"

    @api.model
    def _ai_create_loan_application(self, person_education, person_age, loan_intent, person_income, loan_amnt):
        """
        AI Tool to create a new loan application.
        """
        self.create({
            'person_education': person_education,
            'person_age': person_age,
            'loan_intent': loan_intent,
            'person_income': person_income,
            'loan_amnt': loan_amnt,
        })
        return "Loan application created successfully."

    @api.model
    def _ai_search_loans(self, loan_intent=None):
        """
        AI Tool to search for loan information.
        """
        domain = []
        if loan_intent:
            domain.append(('loan_intent', 'ilike', loan_intent))
        
        loans = self.search(domain)
        result = []
        for loan in loans:
            result.append({
                'loan_intent': loan.loan_intent,
                'interest_rate': loan.loan_int_rate,
                'required_documents': loan.required_documents or "Standard ID documents",
            })
        
        if not result:
            # Fallback: Find all available intents to help the AI
            all_intents = self.search([]).mapped('loan_intent')
            unique_intents = list(set(filter(None, all_intents)))
            return json.dumps({
                "error": "No specific match found.",
                "available_loan_types": unique_intents,
                "message": f"Try searching for one of these categories: {', '.join(unique_intents)}"
            })
            
        return json.dumps(result)

    @api.model
    def action_sync_bank_knowledge(self, agent_id):
        """
        Compiles Bank Data and uploads it to the specified AI Agent.
        """
        agent = self.env['ai.agent'].browse(agent_id)
        if not agent.exists():
            return "Error: Agent not found."

        file_name = "bank_data_snapshot.txt"
        content = self._generate_bank_knowledge_content()
        
        # Check if source already exists
        existing_source = self.env['ai.agent.source'].search([
            ('agent_id', '=', agent.id),
            ('name', '=', file_name)
        ], limit=1)

        if existing_source:
            existing_source.attachment_id.write({
                'raw': content,
                'index_content': content,
            })
            existing_source.write({'status': 'processing'})
            return f"Updated existing knowledge base for Agent '{agent.name}'."
        else:
            attachment = self.env['ir.attachment'].create({
                'name': file_name,
                'type': 'binary',
                'raw': content,
                'mimetype': 'text/plain',
            })
            self.env['ai.agent.source'].create({
                'name': file_name,
                'agent_id': agent.id,
                'attachment_id': attachment.id,
                'type': 'binary',
            })
            return f"Created new knowledge base for Agent '{agent.name}'."
