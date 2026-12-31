# If the key holder is away

This page makes it possible for a second person to keep the shops running when the key holder cannot be reached. It lists **kinds** of keys and where each is written down. **No value, name or address is ever written here**: this repository is public.

The owner fills in the paper copy. Print the page, fill in the blanks by hand, and put it into the envelope.

## 1. When it applies

The second person opens the envelope only when **both** are true:

- the key holder has not answered by telephone and message for ____ hours (RECOMMENDED: 4 hours when a shop is down or money or customers' details are at risk, 48 hours otherwise);
- something in the table of section 4 has happened.

A person named as witness is told before it is opened: ________________

## 2. The kinds of keys

"Where" is a place, such as "envelope, sheet 2" or "password store, folder A". Never the key itself.

| | Kind | Needed to | Where it is written down | Tried on |
|---|---|---|---|---|
| 1 | The password store itself: its address, sign-in and recovery code | Reach most of the others | | |
| 2 | The second step of signing in: recovery codes, or the spare device | Get in without the holder's telephone | | |
| 3 | The telephone number and mailbox that receive codes and "forgot password" letters | Get back into any account | | |
| 4 | Dokploy, for staging and for production | Deploy, go back, read settings and logs | | |
| 5 | The company that rents out the servers: account and invoices | Restart, replace or pay for a server | | |
| 6 | Sign-in to each server (application, workers, database, Insights, staging) | Run the site scripts | | |
| 7 | The database's root password | A restore | | |
| 8 | The ERPNext site: an administrator login | Everything inside the site | | |
| 9 | The site's encryption key | Read stored keys after a restore. Without it each is typed again | | |
| 10 | The bucket with the off-site copies: a key that can read | A restore | | |
| 11 | The domain names and their settings: account and yearly payment | Keep the addresses alive | | |
| 12 | GitHub: a second owner of the organisation | Merge, build and publish images | | |
| 13 | The registry the images come from: a read-only login | Fetch an image to a server | | |
| 14 | Each shop: an administrator login, and where its API keys are revoked | Stop or correct a shop | | |
| 15 | The payment provider | See payments, refund, revoke a key | | |
| 16 | AccessLobby: who looks after our registration | Staff sign-in | | |
| 17 | Outgoing email, when there is one | Letters to customers and staff | | |
| 18 | The picture store | Pictures in the shops | | |
| 19 | AI providers, Google's product file, Delivery HQ | Can wait. Needed only to stop costs | | |

And on one sheet: who to telephone at each shop's team, the server company, the bank and the lawyer.

**Better than a copied password:** give the second person a login of their own wherever the service allows it (rows 4, 5, 8, 11, 12, 14, 15), with the least it needs, kept unused. Then nobody shares a password, the record shows who did what, and it can be taken back.

## 3. The envelope

1. Write the sheets by hand or print them on a printer without memory. Do not email or photograph them.
2. Two envelopes. **A** holds rows 1 to 3. **B** holds this page filled in, the mandate and the rest. Keep them in two places, so that one found envelope opens nothing. The second person knows both places.
3. Seal each. Sign and date across the seal. Write on the outside: "Open only by the mandate inside envelope B. Tell ________ first."
4. A list outside the envelopes says that they exist, where, and the date of the seal.
5. **Each quarter,** with the [restore test](RESTORE_TEST.md): are both seals whole, and has any key changed since? If so: new sheets, new seal, burn the old ones.
6. **Once a year** the second person tries it for real, with the holder beside them and silent: open, sign in to rows 1, 4, 6 and 10, do the restore test alone, seal again. Write the date under "Tried on".
7. After any real opening, or when either person leaves: change every key that was inside.

## 4. What the second person does

Containing first, repairing second. Nothing new is started.

| What has happened | Do | Page |
|---|---|---|
| Something wrong is going out to a shop | Stop sending, smallest step first | [Operations guide](../operations/OPERATIONS_GUIDE.md#stop-everything-that-leaves-the-site) |
| The site does not answer after an update | Go back as the update's own page says. A migrated database needs its backup, not only the old image | [Operations guide](../operations/OPERATIONS_GUIDE.md#updating) |
| The database or a server is lost | Tills go to paper. Then the restore, in order | [Backup and recovery](../operations/BACKUP_AND_RECOVERY.md#if-a-whole-server-is-lost) |
| A key may have leaked | Revoke it where it was made. Ask questions later | [Operations guide](../operations/OPERATIONS_GUIDE.md#an-incident-step-by-step) |
| Customers' details may have leaked | Stop it, keep the evidence, telephone the lawyer the same day | Same |
| A bill stops a service | Pay it, up to the limit in the mandate | |
| Anything else | Write it down and wait | |

Write down the time and each step as you go. The holder gets that list first.

## 5. The mandate

A text to sign. RECOMMENDED wording, not legal advice: let the company's lawyer read it once, above all the limits on money and on customers' details.

> **Mandate for running the systems in my absence**
>
> I, ________________________, give ________________________ (the second key holder) the right to act for me on the systems of ________________________ (the company), under the conditions below.
>
> 1. **When.** Only when I cannot be reached for ____ hours, and one of the events in section 4 of the page "If the key holder is away" has happened. ________________________ is told before the envelope is opened.
> 2. **May.** Stop sending to any shop. Close a shop's sale for a time. Go back to the version that ran before. Restore a copy. Replace a server. Revoke and renew keys. Pay bills that keep these services running, up to ____________ for each event.
> 3. **May not.** Put new functions into production. Change prices, products or who may approve. Change where money is paid to. Send money or refunds other than those already owed to customers. Delete records or copies. Give anybody else access, except staff of the providers who help at that moment.
> 4. **Customers' details** are looked at only as far as the event needs, and leave the company's systems only when the law or the lawyer says so.
> 5. **Afterwards.** The second key holder tells me as soon as I can be reached, gives me the written list of steps, and all keys used are changed within ____ days.
> 6. **Ends** on ____________, or when I take it back in writing, or when either of us leaves the company.
>
> Place and date: ________________________
>
> Key holder: ________________________  Second key holder: ________________________  Witness: ________________________

## 6. What only the owner can decide

- [ ] Who the second person is, and who the witness is
- [ ] The hours in section 1 and the limits in the mandate
- [ ] Where the two envelopes lie
- [ ] Own logins for the second person: which rows
- [ ] The date of the first try

The answers go on the paper copy and not on this page.
