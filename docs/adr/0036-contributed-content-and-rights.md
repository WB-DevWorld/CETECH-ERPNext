# ADR-0036: Contributed content and rights

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the four fields and "private by default" by the teams that build it (ERPNext, PIM and Bridge; storefront; AccessLobby; Matlao; DonLoft). NEEDS VALIDATION: what happens when terms end. UNRESOLVED, for the owner and a lawyer: the standard terms.
- Written by: DonLoft team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Business A makes a photo, a text or a measurement of a product that business B also sells. Who may use it, and what happens when A leaves?

## 2. Competing proposals

- **(1)** Everything on a shared product is shared.
- **(2)** Everything stays private to whoever made it.
- **(3)** Three sorts: *shared facts*, *private*, and *contributed*: owned by one, usable by others on stated terms

## 3. Arguments

- (1) is simplest, and lets B sell with A's work.
- (2) is safe, and every business photographs the same drill again.
- (3) fits what really happens, but *licences for each file are a burden for a small shop*

## 4. Evidence

*Platform's rule:* Google reads [a licence and a creator](https://developers.google.com/search/docs/appearance/structured-data/image-license-metadata?authuser=4) for a picture, and its page names no end date. *Practice:* Icecat, a large catalogue, says that permission to use a brand's material ["might be revoked"](https://iceclog.com/faq-for-merchants/). *No law was read. What a bare fact is, and who owns a photo made by staff, differs by country*

## 5. Agreed conclusion

**(3), and private by default.**

1. Each file and text has an owner, terms, an optional end date and a creator.
2. The terms come from *the way in*: own photo, maker's site, supplier's file, bought. Nobody types them in the normal case.
3. Sharing is a decision by the owner.
4. Bare facts such as size, weight and barcode can be shared. Who supplied them is private, and others see only the kind of source and its age.
5. When terms end or the owner leaves, the file goes from every page that used it, and those products are listed. An order keeps what it showed, unless a take-down says otherwise.
6. A business can state a fact about a shared product, but can't change what another business's page says

## 6. Rationale

Rights can't be made up afterwards for a million pictures. A field that says "own photo" costs nothing on the day it arrives

## 7. Trade-offs

Some pictures will have the wrong terms, because the way in was wrong. A shared product may have no picture for a new seller

## 8. Implementation implications

*PIM:* owner, terms and end date on each media record. *ERPNext and Bridge:* imports carry the terms of the supplier's file. *AccessLobby:* the lasting ID of the business. *DonLoft:* the same four fields on each file it hands over. *The owner, with a lawyer:* the standard terms, and what staff photos and leaving businesses mean in law

## 9. Future considerations

Markets with many sellers, a maker's own media feed, and AI pictures made from somebody's photo, which take over that photo's terms

## What the other teams said, and what changed

Yes from us, the storefront, AccessLobby, Matlao, POII and Tool Tracker.

- A member's photo in a post is never a product photo without their yes (Matlao).

The author's own marks, written before some of the answers above: Points 1, 2, 4 and 6: **RECOMMENDED**, and only the fields are needed early. Points 3 and 5: **NEEDS VALIDATION**, with one supplier's real terms. *What the terms say:* **UNRESOLVED**, the owner's decision with a lawyer.
