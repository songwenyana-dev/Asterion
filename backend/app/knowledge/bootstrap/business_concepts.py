from ..model.business_concept import BusinessConcept, Provenance, SemanticType
from .metadata.metadata_keys import MetadataKeys as _K
from .metadata.domain import Domain as _D
from .metadata.concept_kind import ConceptKind as _CK
from .metadata.measurement import Measurement as _M
from .metadata.aggregation import Aggregation as _A
from .metadata.temporal_type import TemporalType as _T

_BOOTSTRAP = Provenance(
    source="manual_bootstrap",
    evidence={"method": "manual_bootstrap", "rationale": "Core business concept"},
    confidence=1.0,
)

# ===========================================================================
# FINANCE — Complete Domain
# ===========================================================================

# -- Revenue & Direct Costs ------------------------------------------------

FINANCE_REVENUE = BusinessConcept(
    id="finance.revenue",
    name="Revenue",
    description=(
        "Total income generated from business operations before any "
        "deductions. Includes income from product sales, service fees, "
        "subscriptions, licensing, and other operating activities. "
        "Excludes non-operating income such as investment gains."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "revenue",
        "total_revenue",
        "gross_revenue",
        "operating_revenue",
        "revenue_amount",
        "revenue_value",
        "turnover",
        "sales_revenue",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_COST = BusinessConcept(
    id="finance.cost",
    name="Cost",
    description=(
        "Expenditure directly incurred in producing goods or delivering "
        "services. Includes direct materials, direct labor, and "
        "manufacturing overhead. Often referred to as Cost of Goods Sold "
        "(COGS) in product-based businesses. Excludes operating expenses "
        "such as marketing, administration, and rent."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "cost",
        "total_cost",
        "direct_cost",
        "cogs",
        "cost_of_goods_sold",
        "cost_of_sales",
        "production_cost",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_EXPENSE = BusinessConcept(
    id="finance.expense",
    name="Expense",
    description=(
        "Operating expenditure incurred to run the business that is not "
        "directly tied to production. Includes salaries, rent, utilities, "
        "marketing, travel, insurance, and administrative costs. Expenses "
        "are period costs: they are recognized in the period incurred "
        "rather than being matched to specific units of production."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "expense",
        "total_expense",
        "operating_expense",
        "opex",
        "overhead",
        "sgna",
        "administrative_expense",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

# -- Profit Family ---------------------------------------------------------

FINANCE_PROFIT = BusinessConcept(
    id="finance.profit",
    name="Profit",
    description=(
        "Generic financial gain after deducting some set of costs from "
        "revenue. Used only when the specific profit type cannot be "
        "determined from the data. When the exact measure is known, prefer "
        "finance.gross_profit, finance.operating_profit, finance.ebit, "
        "finance.ebitda, or finance.net_profit."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "profit",
        "profit_amount",
        "total_profit",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_GROSS_PROFIT = BusinessConcept(
    id="finance.gross_profit",
    name="Gross Profit",
    description=(
        "Revenue minus Cost of Goods Sold. Measures the profit remaining "
        "after deducting direct production costs, before operating "
        "expenses, tax, and interest. Indicates production efficiency."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "gross_profit",
        "gross_profit_amount",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_OPERATING_PROFIT = BusinessConcept(
    id="finance.operating_profit",
    name="Operating Profit",
    description=(
        "Gross Profit minus operating expenses (salaries, rent, marketing, "
        "etc.). Represents profit from core business operations before "
        "interest and tax. Some reporting standards treat this as equivalent "
        "to EBIT; others distinguish them when non-operating items are present."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "operating_profit",
        "operating_profit_amount",
        "operating_income",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_EBIT = BusinessConcept(
    id="finance.ebit",
    name="EBIT",
    description=(
        "Earnings Before Interest and Tax. A standardized accounting metric "
        "measuring operating performance. Calculated as Revenue minus "
        "operating expenses, excluding interest and income tax. Closely "
        "related to Operating Profit but may differ when a company reports "
        "non-operating income or expenses above the EBIT line."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "ebit",
        "earnings_before_interest_and_tax",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_EBITDA = BusinessConcept(
    id="finance.ebitda",
    name="EBITDA",
    description=(
        "Earnings Before Interest, Tax, Depreciation, and Amortization. "
        "A measure of operating cash flow that excludes non-cash expenses "
        "and financing costs. Widely used for valuation and comparing "
        "profitability across companies with different capital structures."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "ebitda",
        "earnings_before_interest_tax_depreciation_and_amortization",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_NET_PROFIT = BusinessConcept(
    id="finance.net_profit",
    name="Net Profit",
    description=(
        "The final profit remaining after all expenses, interest, tax, "
        "depreciation, and amortization have been deducted from revenue. "
        "Also called the bottom line. Represents the actual earnings "
        "available to shareholders or for reinvestment."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "net_profit",
        "net_income",
        "net_earnings",
        "profit_after_tax",
        "pat",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

# -- Margin Family ---------------------------------------------------------

FINANCE_GROSS_MARGIN_RATE = BusinessConcept(
    id="finance.gross_margin_rate",
    name="Gross Margin Rate",
    description=(
        "Gross Profit expressed as a percentage of Revenue. Measures "
        "production efficiency as a ratio: (Revenue - Cost) / Revenue. "
        "Higher rates indicate more profitable production."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "gross_margin",
        "gross_margin_pct",
        "gross_margin_percent",
        "gross_profit_margin",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.PERCENTAGE,
        _K.AGGREGATION: _A.MEAN,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_OPERATING_MARGIN_RATE = BusinessConcept(
    id="finance.operating_margin_rate",
    name="Operating Margin Rate",
    description=(
        "Operating Profit expressed as a percentage of Revenue. Measures "
        "operational efficiency: Operating Profit / Revenue. Indicates how "
        "well the company converts revenue into profit from core operations."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "operating_margin",
        "operating_margin_pct",
        "operating_margin_percent",
        "operating_profit_margin",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.PERCENTAGE,
        _K.AGGREGATION: _A.MEAN,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_NET_MARGIN_RATE = BusinessConcept(
    id="finance.net_margin_rate",
    name="Net Margin Rate",
    description=(
        "Net Profit expressed as a percentage of Revenue. Measures overall "
        "profitability after all expenses: Net Profit / Revenue. Represents "
        "the final portion of each revenue dollar retained as earnings."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "net_margin",
        "net_margin_pct",
        "net_margin_percent",
        "net_profit_margin",
        "profit_margin",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.PERCENTAGE,
        _K.AGGREGATION: _A.MEAN,
    },
    provenance=_BOOTSTRAP,
)

# -- Tax Family ------------------------------------------------------------

FINANCE_TAX_AMOUNT = BusinessConcept(
    id="finance.tax_amount",
    name="Tax Amount",
    description=(
        "Monetary amount of tax charged, collected, or paid. Represents "
        "the absolute currency value of a tax obligation or payment. "
        "Distinct from tax rate, which expresses tax as a percentage."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "tax",
        "tax_amount",
        "total_tax",
        "tax_charged",
        "tax_paid",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_TAX_RATE = BusinessConcept(
    id="finance.tax_rate",
    name="Tax Rate",
    description=(
        "The percentage rate at which tax is applied to a taxable amount. "
        "Expressed as a proportion (e.g., 0.20 for 20%). Distinct from "
        "tax amount, which is the resulting currency value."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "tax_rate",
        "tax_rate_pct",
        "tax_percent",
        "vat_rate",
        "effective_tax_rate",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.PERCENTAGE,
        _K.AGGREGATION: _A.MEAN,
    },
    provenance=_BOOTSTRAP,
)

# -- Discount Family -------------------------------------------------------

FINANCE_DISCOUNT_AMOUNT = BusinessConcept(
    id="finance.discount_amount",
    name="Discount Amount",
    description=(
        "The absolute currency value of a price reduction applied to a "
        "transaction. Represents the monetary discount given, not the "
        "percentage rate. Distinct from discount rate."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "discount",
        "discount_amount",
        "total_discount",
        "discount_value",
        "price_reduction",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_DISCOUNT_RATE = BusinessConcept(
    id="finance.discount_rate",
    name="Discount Rate",
    description=(
        "The percentage rate at which a price is reduced. Expressed as "
        "a proportion of the original price. Distinct from discount amount, "
        "which is the resulting currency value."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "discount_rate",
        "discount_pct",
        "discount_percent",
        "discount_percentage",
        "markdown_rate",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.PERCENTAGE,
        _K.AGGREGATION: _A.MEAN,
    },
    provenance=_BOOTSTRAP,
)

# -- Invoice (Event + Measure) ---------------------------------------------

FINANCE_INVOICE = BusinessConcept(
    id="finance.invoice",
    name="Invoice",
    description=(
        "A commercial document issued by a seller to a buyer requesting "
        "payment for goods or services delivered. An invoice may reference "
        "multiple monetary amounts including invoice amount, tax amount, "
        "and discount amount. This concept represents the invoice as an "
        "event or document, not the monetary value."
    ),
    semantic_type=SemanticType.EVENT,
    aliases=frozenset({
        "invoice",
        "invoice_id",
        "invoice_number",
        "invoice_no",
        "bill",
        "billing_document",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.EVENT,
        _K.AGGREGATION: _A.COUNT,
        _K.TEMPORAL: _T.DATE,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_INVOICE_AMOUNT = BusinessConcept(
    id="finance.invoice_amount",
    name="Invoice Amount",
    description=(
        "The monetary value associated with an invoice. Represents the "
        "financial measure of the invoice, not the invoice document itself. "
        "May be before or after adjustments depending on business context."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "invoice_amount",
        "invoice_value",
        "invoice_total",
        "amount_billed",
        "billed_amount",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

# -- Payment (Event + Measure) ---------------------------------------------

FINANCE_PAYMENT = BusinessConcept(
    id="finance.payment",
    name="Payment",
    description=(
        "A transfer of funds from a buyer to a seller in settlement of "
        "an invoice or obligation. Represents the payment event, not the "
        "monetary amount. A payment may settle one or more invoices fully "
        "or partially."
    ),
    semantic_type=SemanticType.EVENT,
    aliases=frozenset({
        "payment",
        "payment_id",
        "payment_number",
        "payment_reference",
        "transaction",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.EVENT,
        _K.AGGREGATION: _A.COUNT,
        _K.TEMPORAL: _T.DATE,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_PAYMENT_AMOUNT = BusinessConcept(
    id="finance.payment_amount",
    name="Payment Amount",
    description=(
        "The monetary value of a payment transaction. Represents the "
        "financial measure of the payment, not the payment event itself. "
        "May apply to a single invoice or be distributed across multiple "
        "invoices."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "payment_amount",
        "payment_value",
        "amount_paid",
        "paid_amount",
        "settlement_amount",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

# -- Budget -----------------------------------------------------------------

FINANCE_BUDGET = BusinessConcept(
    id="finance.budget",
    name="Budget",
    description=(
        "A planned or approved financial or operational target for a "
        "defined period. Budgets may apply to revenue, costs, expenses, "
        "profit, headcount, production, or any other measurable business "
        "activity. Distinguished from actuals and forecasts."
    ),
    semantic_type=SemanticType.CONSTRAINT,
    aliases=frozenset({
        "budget",
        "budget_amount",
        "budgeted",
        "planned",
        "planned_amount",
        "target_amount",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

# -- Balance Sheet ---------------------------------------------------------

FINANCE_ASSET = BusinessConcept(
    id="finance.asset",
    name="Asset",
    description=(
        "A resource controlled by an organization as a result of past "
        "events and from which future economic benefits are expected to "
        "flow. Assets may be current (cash, inventory, receivables) or "
        "non-current (property, equipment, intangibles)."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "asset",
        "total_assets",
        "asset_value",
        "asset_amount",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

FINANCE_LIABILITY = BusinessConcept(
    id="finance.liability",
    name="Liability",
    description=(
        "A present obligation of the organization arising from past "
        "events, the settlement of which is expected to result in an "
        "outflow of resources. Liabilities may be current (payables, "
        "accrued expenses) or non-current (loans, bonds, lease obligations)."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "liability",
        "total_liabilities",
        "liability_amount",
        "debt",
        "obligation",
    }),
    metadata={
        _K.DOMAIN: _D.FINANCE,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.SUM,
    },
    provenance=_BOOTSTRAP,
)

# ===========================================================================
# HUMAN RESOURCES — Employee & Compensation Domain
# ===========================================================================

HR_SALARY = BusinessConcept(
    id="human_resources.salary",
    name="Salary",
    description=(
        "Monetary compensation paid to an employee for work performed. "
        "Typically expressed as annual or periodic amounts before or after "
        "deductions depending on context."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "salary",
        "salaries",
        "compensation",
        "pay",
        "wage",
        "wages",
        "annual_salary",
        "base_salary",
        "gross_salary",
    }),
    metadata={
        _K.DOMAIN: _D.HUMAN_RESOURCES,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.CURRENCY,
        _K.AGGREGATION: _A.MEAN,
    },
    provenance=_BOOTSTRAP,
)

HR_EMPLOYEE = BusinessConcept(
    id="human_resources.employee",
    name="Employee",
    description=(
        "An individual employed by the organization. Employees are distinct "
        "entities with identity, roles, and compensation."
    ),
    semantic_type=SemanticType.ENTITY,
    aliases=frozenset({
        "employee",
        "employees",
        "staff",
        "worker",
        "personnel",
        "headcount",
    }),
    metadata={
        _K.DOMAIN: _D.HUMAN_RESOURCES,
        _K.KIND: _CK.IDENTIFIER,
        _K.MEASUREMENT: _M.COUNT,
        _K.AGGREGATION: _A.COUNT,
    },
    provenance=_BOOTSTRAP,
)

HR_DEPARTMENT = BusinessConcept(
    id="human_resources.department",
    name="Department",
    description=(
        "A functional unit within the organization that groups employees "
        "by specialization, function, or operational responsibility."
    ),
    semantic_type=SemanticType.ENTITY,
    aliases=frozenset({
        "department",
        "dept",
        "division",
        "unit",
        "team",
        "function",
    }),
    metadata={
        _K.DOMAIN: _D.HUMAN_RESOURCES,
        _K.KIND: _CK.DIMENSION,
        _K.MEASUREMENT: _M.TEXT,
        _K.AGGREGATION: _A.COUNT,
    },
    provenance=_BOOTSTRAP,
)

HR_AGE = BusinessConcept(
    id="human_resources.age",
    name="Age",
    description=(
        "The age of an employee in years. Used for demographic analysis, "
        "compensation benchmarking, and workforce planning."
    ),
    semantic_type=SemanticType.METRIC,
    aliases=frozenset({
        "age",
        "years_old",
        "employee_age",
    }),
    metadata={
        _K.DOMAIN: _D.HUMAN_RESOURCES,
        _K.KIND: _CK.MEASURE,
        _K.MEASUREMENT: _M.QUANTITY,
        _K.AGGREGATION: _A.MEAN,
    },
    provenance=_BOOTSTRAP,
)

HR_EMPLOYEE_ID = BusinessConcept(
    id="human_resources.employee_id",
    name="Employee ID",
    description=(
        "A unique identifier assigned to each employee. Used to "
        "distinguish individuals in HR records, payroll, and "
        "organizational systems."
    ),
    semantic_type=SemanticType.ENTITY,
    aliases=frozenset({
        "employeeid",
        "employee_id",
        "emp_id",
        "worker_id",
        "staff_id",
        "id",
    }),
    metadata={
        _K.DOMAIN: _D.HUMAN_RESOURCES,
        _K.KIND: _CK.IDENTIFIER,
        _K.MEASUREMENT: _M.NONE,
        _K.AGGREGATION: _A.COUNT,
    },
    provenance=_BOOTSTRAP,
)

HR_EMPLOYEE_NAME = BusinessConcept(
    id="human_resources.employee_name",
    name="Employee Name",
    description=(
        "The full name of an employee. A descriptive attribute used for "
        "identification and reporting, not typically used for aggregation."
    ),
    semantic_type=SemanticType.ENTITY,
    aliases=frozenset({
        "name",
        "employee_name",
        "full_name",
        "person_name",
    }),
    metadata={
        _K.DOMAIN: _D.HUMAN_RESOURCES,
        _K.KIND: _CK.ATTRIBUTE,
        _K.MEASUREMENT: _M.TEXT,
        _K.AGGREGATION: _A.NONE,
    },
    provenance=_BOOTSTRAP,
)