# This file is part of Tryton.  The COPYRIGHT file at the top level of
# this repository contains the full copyright notices and license terms.

from trytond.model import ModelView, ModelSQL, fields
from trytond.pool import PoolMeta
from trytond.pyson import Eval


class Category(metaclass=PoolMeta):
    __name__ = 'product.category'

    location_accounts = fields.One2Many(
        'product.category-stock.location-account.account', 'category',
        'Location Account')

    def compute_location_account(self, location, company=None):
        for la in self.location_accounts:
            if la.location != location:
                continue
            if company and la.account.company != company:
                continue
            return la.account


class CategoryLocationAccount(ModelSQL, ModelView):
    "Category - Location - Account"
    __name__ = 'product.category-stock.location-account.account'

    category = fields.Many2One('product.category', 'Category', required=True,
        ondelete='CASCADE',
        context={
            'company': Eval('company', -1),
            },
        depends=['company'])
    location = fields.Many2One('stock.location', 'Location', required=True,
        ondelete='CASCADE',
        domain=[
            ('type', 'not in', ['view', 'warehouse'])
        ])
    account = fields.Many2One('account.account', 'Account', required=True,
        ondelete='CASCADE',
        domain=[
            ('type', '!=', None),
            ('closed', '=', False),
            ('type.stock', '=', True)
            ])
    company = fields.Function(fields.Many2One('company.company', 'Company'),
        'get_company', searcher='search_company')

    def get_company(self, name=None):
        if self.account:
            return self.account.company

    @classmethod
    def search_company(cls, name, clause):
        return [('account.%s' % name,) + tuple(clause[1:])]

    def get_rec_name(self, name):
        parts = []
        if self.account:
            parts.append(self.account.rec_name)
        if self.category:
            parts.append(self.category.rec_name)
        return ' — '.join(parts) or super().get_rec_name(name)

    @classmethod
    def search_rec_name(cls, name, clause):
        operator = 'AND' if clause[1].startswith(('!', 'not ')) else 'OR'
        return [operator,
            ('account.rec_name', *clause[1:]),
            ('category.rec_name', *clause[1:]),
            ]
