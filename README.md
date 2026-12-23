# DeskFlow

**DeskFlow** is a custom Frappe Framework application for internal enterprise operations—combining an **IT Service Desk** with SLA tracking and an **Expense Reimbursement Hub** with budget validation and multi-stage approval workflows.

## Key Features

### 1. Service Tickets & SLA Management
- **Custom DocType:** `Service Ticket` linked with `SLA Policy`.
- **Automated Deadlines:** Calculates response and resolution due dates based on priority and category.
- **Background SLA Breach Detection:** A scheduled job (`desk_flow.tasks.check_sla_breaches`) runs every **15 minutes** via `scheduler_events` to flag overdue open tickets with `sla_breached = 1`.
- **Lifecycle Workflow (`Service Ticket Workflow`):** Enforces valid state transitions (`Open` → `Assigned` → `In Progress` / `Waiting on User` → `Resolved` → `Closed`) with role-based permissions.

### 2. Expense Claims & Budget Validation
- **Submittable DocType:** `Expense Claim` validated against `Department Budget`.
- **Budget & Receipt Rules:** Automatically verifies available budget utilization and receipt attachment requirements before submission.
- **Approval Workflow (`Expense Claim Workflow`):** Multi-level flow (`Draft` → `Pending Manager` → `Pending Finance` → `Approved` / `Paid` / `Rejected`) where finance approval submits the document (`docstatus = 1`) and updates `Department Budget` utilized and remaining amounts.

### 3. Reporting & Analytics
- **Report Builder Reports:**
  - `Ticket SLA Tracker` — Active tickets with priority, status, assignee, `resolution_due`, and `sla_breached` flags.
  - `Department Budget Utilization` — Allocated, utilized, and remaining amounts by department and fiscal year.
- **Dashboard Charts:**
  - `Open Tickets by Priority` (Bar chart)
  - `Expense Claims by Department` (Donut chart, Sum of `total_amount`)

## Roles
- `Ops Employee`
- `Support Agent`
- `Department Manager`
- `Finance Reviewer`
- `Accounts Payable`
- `Ops Admin`

*(Exported as fixtures along with Workflows, Workflow States, and Workflow Action Masters.)*

## Installation

From your `frappe-bench` directory:

```bash
bench get-app [https://github.com/Anshshah26/DeskFlow.git](https://github.com/Anshshah26/DeskFlow.git)
bench --site <your-site-name> install-app desk_flow
bench --site <your-site-name> migrate
bench --site <your-site-name> clear-cache
