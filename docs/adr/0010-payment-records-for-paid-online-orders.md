# ADR-0010: Paid online orders get payment records in ERPNext

- Status: Accepted (Frank, 17 Dec 2026: "Should paid online orders create payment records in ERPNext? Yes"). Replaces the rule of 20 Nov 2026 ("check references only; no Payment Entry").
- Date: 2026-12-17

## Context
Up to now a store order kept its payment method and reference, a Sales Manager checked doubtful ones by hand, and nothing went into ERPNext's books (ARCHITECTURE.md §4, "No Payment Entry").

## Decision
For a paid online order (WooCommerce or Medusa), the Bridge makes a **draft** Payment Entry against the order's draft Sales Order: the store's accepted amount, the payment reference, the company, and the account chosen for that payment method on the store's connection. The Bridge never submits it; a person in Accounts does. Off by default, per connection. An order waiting for a person over its payment (a reference used twice, a refund, Paystack without a reference) gets none until a person says the payment is right.

## Reasons
Frank's answer. A draft keeps the books untouched until a person has checked it, as with draft Sales Orders.

## Consequences
ARCHITECTURE.md §4 "Payment outcome" row changes. The Bridge gains a payment-method-to-account table on the Store Connection. A Paystack check against Paystack itself still needs a key from Frank and is not part of this.

## Alternatives rejected
Submitted Payment Entries (books changed with no person); references only (Frank's answer replaces it).
