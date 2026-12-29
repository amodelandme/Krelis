# Krelis Ledger

A multi-tenant, append-only double-entry ledger. It records money movements so that nothing is created, lost or spent twice, and history is never edited.

## Language

### Money

**Money**:
An amount expressed in whole **Minor Units** of one **Currency**.
_Avoid_: Amount without a currency

**Minor Unit**:
The smallest unit Krelis records for a **Currency**, such as a US cent or a Japanese yen.
_Avoid_: Cent as a universal unit

**Currency**:
The denomination of **Money**, identified by a code such as USD or JPY.
_Avoid_: Currency symbol as an identifier

### Journals

**Journal**:
A permanent record of one money movement, made of two or more **Lines** in one **Currency**. Total **Debits** equal total **Credits**.
_Avoid_: Transaction, entry, posting

**Post a Journal**:
To record a **Journal** and all its **Lines** together in the ledger.
_Avoid_: Using posting as the name of the record

**Dry Run**:
A simulation that checks whether a **Journal** could be posted under the observed conditions. It reserves no funds and gives no guarantee that a later posting will succeed.
_Avoid_: Hold, preauthorization

**External Reference**:
An identifier the source system supplies for one financial instruction recorded as a **Journal**. The source and External Reference together identify at most one **Journal** within a **Tenant**.
_Avoid_: Journal ID, idempotency key

**Line**:
One positive amount, marked as a **Debit** or a **Credit**, on one **Posting Account**. Every **Line** belongs to exactly one **Journal**.
_Avoid_: Leg, entry, split

**Direction**:
Whether a **Line** is a **Debit** or a **Credit**.
_Avoid_: Sign, side

**Debit**:
The **Direction** that increases Asset and Expense **Accounts** and decreases the other three types. It does not mean "money out".
_Avoid_: Withdrawal, charge

**Credit**:
The **Direction** that increases Liability, Equity and Revenue **Accounts** and decreases the other two types. It does not mean "money in".
_Avoid_: Deposit, refund

**Reversal**:
A **Journal** that mirrors an earlier one in full, swapping each **Debit** and **Credit**, to cancel its effect. Both stay on record.
_Avoid_: Refund, undo, void

**Correction**:
A **Reversal** and a replacement **Journal** recorded together to correct a movement. If either fails, neither takes effect. Both refer to the original **Journal** and each has its own **External Reference**.
_Avoid_: Edit, adjustment, amendment

### Accounts

**Account**:
A named place in a **Tenant**'s book where money is tracked, such as "Operating Cash" or "Payable to Merchant A". It is either a **Posting Account** or a **Summary Account**.
_Avoid_: Customer, user, wallet

**Account Kind**:
Whether an **Account** accepts **Lines** (Posting) or groups other **Accounts** (Summary).
_Avoid_: Account Type

**Account Type**:
The accounting classification of an **Account** as **Asset**, **Liability**, **Equity**, **Revenue** or **Expense**. It determines the **Normal Side**.
_Avoid_: Account Kind

**Chart of Accounts**:
The tree of every **Account** in a **Tenant**'s book.
_Avoid_: Account list, account hierarchy

**Posting Account**:
An **Account** in one **Currency** that **Lines** can be recorded on.
_Avoid_: Leaf account, detail account

**Summary Account**:
An **Account** that only groups other **Accounts** and has no **Currency** of its own. It shows a separate total for each **Currency**.
_Avoid_: Parent account, header account, group

**Normal Side**:
The **Direction** that increases an **Account**: **Debit** for Asset and Expense, **Credit** for Liability, Equity and Revenue.
_Avoid_: Natural balance

**Balance Rule**:
The limit on how far an ordinary **Journal** or a new **Hold** may lower **Available Balance**. A **Posting Account** may allow any overdraft, no overdraft or an overdraft up to a fixed amount.
_Avoid_: Credit limit, overdraft setting

**Frozen Account**:
A **Posting Account** temporarily blocked from new activity, apart from **Reversals** and the release of existing **Holds**.
_Avoid_: Suspended, locked, disabled

**Closed Account**:
An **Account** permanently retired from use.
_Avoid_: Deleted, archived, inactive

### Account types

**Asset**:
An **Account Type** for what the business owns or is owed, such as cash in the bank.
_Avoid_: Funds

**Liability**:
An **Account Type** for what the business owes others, such as money due to a merchant.
_Avoid_: Debt

**Equity**:
An **Account Type** for what belongs to the owners once **Liabilities** are taken from **Assets**.
_Avoid_: Capital, net worth

**Revenue**:
An **Account Type** for what the business earns, such as fees.
_Avoid_: Income, sales

**Expense**:
An **Account Type** for what the business spends to operate, such as bank charges.
_Avoid_: Cost

### Balances

**Net Effect**:
The combined change to one **Posting Account** from all its **Lines** in a single **Journal**, measured on its **Normal Side**.
_Avoid_: Gross amount

**Posted Balance**:
The total of all posted **Lines** on a **Posting Account**. The ledger displays it on the **Normal Side**.
_Avoid_: Current balance, cleared balance

**Available Balance**:
The **Posted Balance** minus the sum of the **Reserved Remainders** of all **Active Holds** that would decrease this **Posting Account**’s balance. Potential increases add nothing.
_Avoid_: Free balance, spendable balance

**Trial Balance**:
A report of **Account** balances at a point in time. Total **Debits** equal total **Credits** within each **Currency**.
_Avoid_: Balance sheet, reconciliation

### Holds

**Hold**:
A fixed amount set aside for a limited time between two **Posting Accounts**. The number and size of installments can be unknown at creation.
_Avoid_: Pending transfer, reservation

**Original Hold Amount**:
The fixed amount authorized when a **Hold** is created.
_Avoid_: Remaining amount

**Cumulative Amount Posted**:
The sum of all installments posted against a **Hold**, including any whose **Journals** were later reversed.
_Avoid_: Net payments

**Reserved Remainder**:
For an **Active Hold**, the **Original Hold Amount** minus the **Cumulative Amount Posted**. Once the **Hold** ends, the Reserved Remainder is zero.
_Avoid_: Available Balance

**Active Hold**:
A **Hold** that has yet to end through posting, **Void** or expiry. Its state is **Pending** or **PartiallyPosted**.
_Avoid_: Pending as a name for both active states

**Post (a Hold)**:
To record an installment as a new **Journal** linked to the **Hold**. Each installment uses some or all of the **Reserved Remainder**.
_Avoid_: Capture, settle

**Final Post**:
An installment explicitly marked as the last one, releasing any unused **Reserved Remainder**. Using the entire **Reserved Remainder** also ends the **Hold** without a final designation.
_Avoid_: Void

**Void**:
To end an **Active Hold** deliberately and release only its **Reserved Remainder**. Earlier **Journals** stand.
_Avoid_: Reverse, delete

**Expire**:
For an **Active Hold** to reach its original deadline and release only its **Reserved Remainder**. Earlier **Journals** stand.
_Avoid_: Time out, lapse

### Hold states

**Pending**:
An **Active Hold** awaiting its first installment.
_Avoid_: Unposted Journal

**PartiallyPosted**:
An **Active Hold** with at least one installment posted and a positive **Reserved Remainder**.
_Avoid_: Pending

**Posted**:
A **Hold** that ended through a **Final Post** or an installment that used the entire **Reserved Remainder**.
_Avoid_: Paid in full

**Voided**:
A **Hold** that ended through a **Void**.
_Avoid_: Reversed

**Expired**:
A **Hold** that ended when its deadline passed, even if the ledger has yet to record the state change.
_Avoid_: Voided

### Time

**Effective Date**:
The calendar date on which a **Journal** counts for business purposes. A January fee recorded on February 2 can have an **Effective Date** of January 31.
_Avoid_: Value date, transaction date

**Posted Time**:
The moment the ledger recorded a **Journal**. For the January fee, this instant falls on February 2.
_Avoid_: Created date, booking date

**Backdating**:
Recording a **Journal** with an **Effective Date** earlier than today.
_Avoid_: Back-posting

**Period**:
One calendar month of a **Tenant**'s book. Its state decides who may still record **Journals** with an **Effective Date** in that month.
_Avoid_: Month-end, fiscal period

**First Period**:
The earliest **Period** a **Tenant** chooses to include in its book. It can precede the first **Journal**.
_Avoid_: Registration month, first posting month

**Open**:
A **Period** that accepts **Journals** from anyone allowed to record them.
_Avoid_: Active, current

**SoftClosed**:
A **Period** under final review. Only an Accountant with a reason may post an ordinary **Journal** in this month. **Hold** installments require an **Open** Period.
_Avoid_: Pending close

**Locked**:
A **Period** that accepts no **Journals**, because its figures are final.
_Avoid_: Closed, frozen

### Ownership

**Tenant**:
An organization whose book is kept separate from every other.
_Avoid_: Customer, client, organization

**Platform operator**:
A person authorized to verify an organization and its first two designated administrators for [initial Tenant onboarding](docs/adr/0016-human-sign-in.md#initial-tenant-onboarding). This authority expires permanently for that **Tenant** at activation.
_Avoid_: Operator, TenantAdmin

**Client**:
A caller within a **Tenant** whose identity persists when its credentials change.
_Avoid_: API key, Tenant

**Idempotency Key**:
An identifier a **Client** reuses when retrying the same instruction.
_Avoid_: External Reference, Journal ID

### Event delivery

**Event ID**:
A stable identifier for one event. Repeated deliveries of that event carry the same identifier.
_Avoid_: Cursor

**Security Notification**:
A restricted event that tells a **Tenant**’s notification service which users to notify about a security action. It carries opaque recipient references. Publication does not establish receipt by the user.
_Avoid_: Audit record, delivery receipt

**Delivery Position**:
An event’s place in the publication order of one **Tenant**.
_Avoid_: Commit order, Posted Time

**Cursor**:
A saved point in a **Tenant**’s published event stream from which a consumer can resume reading.
_Avoid_: Event ID

## Worked example

A broker advances $1,000 to a merchant and keeps a $50 fee. First, one **Journal** records what the merchant owes and where the money goes:

| Account | Type | Debit | Credit |
| --- | --- | --- | --- |
| Advances Receivable | Asset | $1,000 | |
| Payable to Merchant | Liability | | $950 |
| Fee Revenue | Revenue | | $50 |
| **Total** | | **$1,000** | **$1,000** |

The merchant now owes the broker $1,000, the broker owes the merchant $950 in cash, and the broker has earned $50. When the cash is sent, a second **Journal** debits Payable to Merchant and credits Operating Cash, $950 each. The payable returns to zero.
