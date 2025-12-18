# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    "name": "AI Bank Chatbot",
    "summary": "AI integration for Bank Chatbot.",
    "sequence": 15,
    "description": "Allows the AI agent to interact with Bank Loan and Bank Card models.",
    "author": "Sysnova",
    "version": "1.0",
    "category": "Hidden",
    "license": "OEEL-1",
    "depends": ["ai_app", "Bank_Chatbot"],
    "auto_install": True,
    "data": [
        "data/ir_actions_server_tools.xml",
        "data/ai_topic.xml",
    ],
}
