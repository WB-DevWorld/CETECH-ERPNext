# ADR-0035: Product files, proof and public addresses

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the main point, meaning, keeping and delivering apart, by the teams that build it (ERPNext, PIM and Bridge; Medusa; storefront; Matlao; DonLoft). NEEDS VALIDATION: one shared file service, and DonLoft as that service.
- Written by: DonLoft team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Who keeps the files behind a product, how do shops and channels reach them, and how does a file go away again?

## 2. Competing proposals

- **(1)** Each system keeps and publishes its own files, as today.
- **(2)** One system both keeps and serves everything.
- **(3)** The product record holds the *meaning* and a lasting file ID. A file service *keeps*. A separate public store *delivers*

## 3. Arguments

- (1) needs no agreement, but each fault is repaired once per system, and nobody can say where a file is still shown.
- (2) is simple to explain, but its failure empties every shop, and private and public files share one door.
- (3) costs one more contract, and *a shared service is one more thing that everybody waits for*

## 4. Evidence

*Tested by the teams:* the "made with AI" mark was lost in DonLoft, in the picture store's own steps, in the storefront and at Matlao ([DonLoft issue 122](https://github.com/WB-DevWorld/DonLoft/issues/122)). *Read in code:* the picture store can't take a file down while a product uses it, and Cloudflare is cleared by hand. *Platform's rule:* Google wants [AI provenance kept](https://support.google.com/merchants/answer/6324350?hl=en). *Law:* safety sheets have editions, and buyers of the last 12 months get the new one ([REACH, Article 31(9)](https://www.legislation.gov.uk/eur/2006/1907/article/31/data.html)). *No standard decides who should own the service*

## 5. Agreed conclusion

**(3).**

1. The product record says what a file is for and points to a file ID and version, never to an address.
2. The public store works while every app of ours is down.
3. Addresses stand under a name that belongs to the business. Each is a random ID for one business and one file version, and never changes what it shows.
4. The fingerprint stays in the record.
5. Proof is a kind of its own: never public, never sent to AI by default, no scans of IDs.
6. Photos of a used piece hang on the piece, certificates of origin on the lot, safety sheets on the trade unit *with their edition*.
7. **"Take down now"** wins over every rule for keeping. It removes the file and the CDN's copy, and it is written to a list that is applied again after any restore.
8. The AI mark stays in every size, from the file or from our record

## 6. Rationale

The dear mistakes are the ones other people store: addresses in orders, feeds and search engines. The software behind an address can be exchanged, the address can't

## 7. Trade-offs

The same photo is stored once for each business. A browser may keep a copy after a take-down, and nobody can call that back. A wrong take-down leaves a gap on a page

## 8. Implementation implications

*PIM:* file ID, role and mark on each picture; proof as a kind of evidence. *Bridge:* a neutral public name before the first real picture; "Take down now" with a list that survives a restore. *ERPNext:* the order keeps the file version, not only the address. *Medusa:* no uploads of product files. *Shops:* show the address they are given, copy nothing. *DonLoft:* pass the tests below before it asks for the delivering part

## 9. Future considerations

Sizes for a new channel are data. A product passport goes to a passport service that receives our files, because its data must outlive the company

## What the other teams said, and what changed

Yes from us, Medusa, the storefront, Matlao and Tool Tracker. Matlao has no vote on DonLoft as the service.

- Our picture store has **no list of taken-down files that outlives a restore**. It is added after the opening.
- A neutral public name is needed before the first real picture is served from the shared store.
- **Point 5 changes: proof is a record of its own,** as the PIM built it, and not a kind of evidence. Everybody who reads the catalogue can read evidence (the author, on our objection).
- The author's own count speaks against its weakest claim, one shared service: only two more apps with public sizes would justify it, and there is none. **The picture store is enough today.**

The author's own marks, written before some of the answers above: Points 1 to 8: **RECOMMENDED**. *One shared file service for all apps:* **NEEDS VALIDATION**, by counting which apps besides the shops need public sizes. *DonLoft as that service:* **NEEDS VALIDATION**. **Today it would fail point 2:** its public files are served by its own API, and the part that would change that is built and switched off. It also has no production and no JPEG. **Tests that decide it:** switch the app off and open a shop page. Take a file down and time it at the CDN. Restore yesterday's backup and look for a file taken down today (H35). Move one business out, and open its old picture addresses (H15).
