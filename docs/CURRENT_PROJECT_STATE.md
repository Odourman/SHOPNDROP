# Current project state — HEALTH II frozen repair candidate

Status: HEALTH_II_TECHNICAL_REPAIR_CANDIDATE_PASS_WITH_LIMITATIONS / NO_PROMOTION.
Authority: issue #1 comment 7675556696. HEALTH I findings 7675505453.
Frozen RC4 F4 parent a5de7b7479af7cc7ccb7b85621e6805ee7f7381d, ROM SHA256 98eadc8767c50f926e29dcfa5936ec5544c2766e51b03ea8e4410c2b0700d45a preserved.
Repair-only commit 3b43151bff5150c6345b725305f04c81c6760ea5; source/ROM qualification commit 302e4d15e9f824b5e819789fac791026196175df.
Selected SHOPNDROP_HEALTH_II_NTSC.bin 16384-byte standard F6 NTSC SHA256 fc60649ac41a0fe0a613ccc87926f5298786f008624dfb2a5d52bc2e8d6c1a5f.
Fresh official SMOKE_PASS, repeat exact build, CI SUCCESS 49134037248. H01 50355 directed cases zero mismatch, 16/16 recovered natural states repaired; 1000000 active frames (1101865 total), 4758/4758 oracle/actual hits, 38182 grace contacts; no mismatch. 29 rule +5 motion, 103 selected timing, 4741 normal raster samples plus 206 timing frames pass. 22 critical indexed tables page-local. 3007 noncontiguous free bank bytes. H02/H05 separately qualified and combined. H03 unchanged. H04 rival4 no checkout in aggressive short rounds, checkouts in other profiles; no liveness theorem. H05 PCM phase difference documented despite exact RGB/state equivalence. H06 active helper/core/source pins reconciled, raw evidence preserved. No hardware or independent VERIFICATION claim. No graphics, AI redesign, merge or release.
Report: docs/HEALTH_II_REPORT.md.
Drive: https://drive.google.com/drive/folders/1OkWCqGDcqndU6tMnihDzwQGstM8Zy85m
Evidence https://drive.google.com/file/d/1c-DG2d5hrtgieEbm4fjTKp4qTMN1XMeZ/view SHA256 6abf6c3d5186f7f33c1f50a26343c6422455ba9a199fca4273993c69842eb7d0
Source https://drive.google.com/file/d/1hVWXDYIJXFbsQJTDTO10LTULH7YyHQAD/view SHA256 f978ceef006ae73d66d7b953400d8d4a6b82846f0b4d19e2c0941eba475993cf
Next: MAIN decision and separately authorized independent VERIFICATION.