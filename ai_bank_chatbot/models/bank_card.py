# Part of Odoo. See LICENSE file for full copyright and licensing details.

import json
from odoo import api, models

class BankCard(models.Model):
    _inherit = 'bank.card'

    # -------------------------------------------------------------------------
    # AUTOMATED SYNC LOGIC
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        # Trigger sync on the main loan model which handles the logic
        self.env['bank.loan']._trigger_ai_sync()
        return records

    def write(self, vals):
        result = super().write(vals)
        self.env['bank.loan']._trigger_ai_sync()
        return result

    def unlink(self):
        result = super().unlink()
        self.env['bank.loan']._trigger_ai_sync()
        return result

    # -------------------------------------------------------------------------
    # AI TOOLS
    # -------------------------------------------------------------------------
    @api.model
    def _ai_search_cards(self, card_type=None, features=None, bank_name=None, max_fees=None):
        """
        AI Tool to search for bank cards with multiple filters.
        """
        domain = []
        if card_type:
            domain.append(('card_type', 'ilike', card_type))
        if features:
            domain.append(('features', 'ilike', features))
        if bank_name:
            domain.append(('bank_name', 'ilike', bank_name))
        
        # Note: fees is a Text field in the base model, so numeric comparison is hard.
        # We will filter strictly if it contains 'Free' or searching by text.
        if max_fees:
            domain.append(('fees', 'ilike', max_fees))

        cards = self.search(domain)
        if not cards:
            return "No cards found matching the criteria."
        
        result = []
        for card in cards:
            result.append({
                'name': card.card_name,
                'bank': card.bank_name,
                'type': card.card_type,
                'network': card.network,
                'features': card.features,
                'fees': card.fees,
                'limits': card.limits,
                'eligibility': card.eligibility,
            })
        
        return json.dumps(result, indent=2)
