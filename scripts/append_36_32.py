# -*- coding: utf-8 -*-
"""Append §36.32 to the link ledger and §0.7 to the asset master list."""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"

CH = u"""
---

### \u00a736.32 \u7c7b\u76ee\u9875\u6b63\u6587 + \u9996\u9875\u5185\u94fe + \u5168\u7ad9\u5199\u6b7b\u6807\u9898\u4fee\u590d\uff082026-12-19\uff09

**\u4e00\u3001\u91cf\u51fa\u6765\u7684\u5206\u5e03\uff081,025 \u4e2a\u96c6\u5408\u9875\uff09**\uff1a\u7a7a\u63cf\u8ff0 **98**\u3001<300 \u5b57\u7b26 **152**\u3001\u2265300 \u5b57\u7b26 **775**\u3001\u667a\u80fd\u96c6\u5408 **351**\u3001\u65e0 SEO \u63cf\u8ff0 **75**\u3002\u7a7a\u63cf\u8ff0\u91cc\u5546\u54c1\u6570\u6700\u5927\u7684\u4e03\u4e2a\u6070\u597d\u90fd\u662f\u9876\u7ea7\u7c7b\u76ee\uff1a`bath` 1,040\u3001`cookware` 939\u3001`holiday-gifts` 746\u3001`seasonal-decor` 746\u3001`kitchen-dining` 523\u3001`appliances` 446\u3001`automotive-lighting` 415\u3002\u4e0a\u4e00\u8f6e GSC \u91cc\u300c\u5df2\u6293\u53d6\u672a\u7d22\u5f15 284 \u6761 /collections/*\u300d\uff0c\u8fd9\u6279\u9875\u9762\u5c31\u662f\u53ea\u6709\u5546\u54c1\u7f51\u683c\u3001\u9ed1\u6d1e\u822c\u7684\u8584\u9875\u3002

**\u4e8c\u3001\u5199\u5165\u7684\u6b63\u6587\uff089 \u7bc7\uff0c\u5168\u90e8\u57fa\u4e8e\u5404\u96c6\u5408\u771f\u5b9e\u5546\u54c1\u6784\u6210\uff0c\u65e0\u4ef7\u683c\u3001\u7eaf ASCII\uff09**

| handle | \u5546\u54c1\u6570 | \u6b63\u6587\u8bcd\u6570 | \u56de\u8bfb\u5b57\u8282 | SEO \u6807\u9898 |
|---|---|---|---|---|
| bath | 1,040 | 208 | 1,459 | Bathroom Vanities, Sinks & Towel Racks \\| ReeWii |
| cookware | 939 | 165 | 1,172 | Cast Iron, Nonstick & Enameled Cookware \\| ReeWii |
| holiday-gifts | 746 | 165 | 1,097 | Wreath Hangers, Ornaments & Advent Calendars \\| ReeWii |
| seasonal-decor | 746 | 163 | 1,048 | Seasonal Decor: Wreaths, Ornaments & Door Decor \\| ReeWii |
| kitchen-dining | 523 | 172 | 1,182 | Meat Grinders, Mixer Parts & Cookware \\| ReeWii |
| appliances | 446 | 175 | 1,171 | Stand Mixer Parts, Liners & Espresso Tools \\| ReeWii |
| automotive-lighting | 415 | 167 | 1,043 | LED Strobe & Beacon Lights for Forklifts, ATV \\| ReeWii |
| disposable-cookware | 51 | 180 | 1,120 | Disposable Aluminum Foil Pans with Lids \\| ReeWii |
| living-room-cozy | 76 | 183 | 1,174 | Cozy Throw Pillow Covers & Blankets \\| ReeWii |

\u6bcf\u7bc7\u7ed3\u6784\u56fa\u5b9a\uff1a\u4e24\u6bb5\u6b63\u6587\uff08\u7b2c\u4e00\u6bb5\u4ea4\u4ee3\u771f\u5b9e\u54c1\u7c7b\uff0c\u7b2c\u4e8c\u6bb5\u8bb2\u771f\u6b63\u5f71\u54cd\u9000\u8d27\u7684\u4e24\u4e2a\u53c2\u6570\uff09+ 4 \u6761\u54c1\u7c7b\u5217\u8868 + 1\u20132 \u6761\u6570\u636e\u9875\u5185\u94fe\u3002\u4f8b\uff1abath \u6307 `bathroom-vanity-clearance` \u4e0e `open-data`\uff1bcookware/kitchen-dining/appliances \u6307 `kitchen-island-aisle-width`\uff1bliving-room-cozy \u6307 `sofa-sizes` + `rug-sizes`\u3002

**\u4e09\u3001\u9996\u9875\u5bf9\u6570\u636e\u96c6\u96f6\u5bfc\u6d41\uff0c\u5df2\u8865\u4e0a**\uff1a\u5ba1\u8ba1 `templates/index.json` \u53d1\u73b0\u9996\u9875 20 \u4e2a\u677f\u5757\u91cc `/pages/` \u94fe\u63a5 15 \u6761\uff08\u5747\u4e3a about/help/inspiration \u7c7b\uff09\uff0c**\u6307\u5411 25 \u4e2a\u6570\u636e\u9875\u7684\u4e3a 0**\u3002\u65b0\u5efa `sections/rw-home-data-pages.liquid`\uff0812 \u5f20\u5361\uff1a11 \u4e2a\u6570\u636e\u9875 + open-data\uff0c\u6bcf\u5f20\u4e00\u53e5\u771f\u5b9e\u4ea4\u4ed8\u5185\u5bb9\uff09\uff0c\u63d2\u5165 index.json \u7b2c 15 \u4f4d\uff08video \u4e4b\u524d\uff09\u3002**\u7ebf\u4e0a\u5b9e\u6d4b\uff1a\u9996\u9875 200\uff0c12/12 \u94fe\u63a5\u5747\u6e32\u67d3**\uff08section id `template--28394092265766__rw_data_pages_01`\uff09\u3002\u9996\u9875\u539f\u6587 HTML 2.6 MB\uff0c\u503c\u5f97\u540e\u7eed\u5355\u72ec\u5904\u7406\u3002

**\u56db\u3001\u4fee\u6389\u4e00\u4e2a\u5f71\u54cd\u5168\u7ad9 1,025 \u9875\u7684\u9519\u8bef**\uff1a`templates/collection.json` \u91cc `collection-description` \u677f\u5757\u7684 `heading` \u88ab\u5199\u6b7b\u4e3a **"Bedroom Furniture"** \u4e14 `show_heading=true`\uff0c\u610f\u5473\u7740\u6bcf\u4e2a\u7c7b\u76ee\u9875\u90fd\u5728\u6b63\u6587\u4e0a\u65b9\u8f93\u51fa\u4e00\u4e2a\u9519\u7684 H2\u3002\u5df2\u6539\u4e3a `heading=""` + `show_heading=false`\uff08\u56de\u843d\u4e3a\u4e0d\u8f93\u51fa\u6807\u9898\uff09\uff0c`number_of_lines_shown` \u4fdd\u6301 `none`\u3002\u540c\u65f6\u6838\u5b9e `snippets/truncate-text.liquid` \u7b2c 138/172 \u884c\u662f `{{ content }}` \u539f\u6837\u8f93\u51fa\uff0c**\u6b63\u6587\u91cc\u7684 `<a>` \u4e0e `<ul>` \u4e0d\u4f1a\u88ab\u5265\u6389**\uff08\u6ce8\u610f\u677f\u5757\u9876\u90e8\u7684 `collection.description | strip_html` \u53ea\u7528\u4e8e `has_content` \u5224\u65ad\uff0c\u4e0d\u7528\u4e8e\u8f93\u51fa\uff09\u3002

**\u4e94\u3001\u96c6\u5408\u9875 FAQ \u5df2\u8fbe 1,025/1,025**\uff1a`custom.faq_json` \u539f\u6709 1,023 \u6761\uff0c\u672c\u8f6e\u8865 `automotive-lighting`\uff08415 \u4ef6\uff0c6 \u95ee\uff09\u4e0e `baking-sifters`\uff0857 \u4ef6\uff0c5 \u95ee\uff09\uff0c\u56de\u8bfb 1,726 B / 1,249 B\u3002\u683c\u5f0f\u4e25\u683c\u5bf9\u9f50\u73b0\u6709\uff1a`[{"q":...,"a":...}]`\uff0c\u7b54\u6848 40\u201355 \u8bcd\u3002

**\u516d\u3001\u67e5\u51fa\u4f46\u672a\u52a8\u7684\u95ee\u9898\uff08\u9700\u4f60\u5b9a\uff09**

1. **5 \u7ec4\u91cd\u590d\u96c6\u5408**\uff08\u5546\u54c1\u96c6\u91cd\u53e0 \u226590%\uff09\uff1a`seasonal-and-holiday-d-cor` == `seasonal-and-holiday-holiday-decor`\uff08216\uff0c100%\uff09\u3001`shoe-racks-and-cabinets` == `storage-shoe-storage`\uff08190\uff0c100%\uff09\u3001`japandi-home-office-desks` == `traditional-home-office-furniture`\uff08128\uff0c100%\uff09\u3001`clothes-racks` == `garment-racks`\uff0899\uff0c95%\uff09\u3001**`new-year-2027` == `thanksgiving-decor`\uff0829\uff0c100%\uff0c\u5efa\u9519\u4e86\uff09**\u3002
2. **\u547d\u540d\u4e0e\u5185\u5bb9\u4e0d\u7b26**\uff1a`paper-towels`\uff0851\uff09\u91cc\u662f\u6e05\u6d01\u7528\u54c1/\u5783\u573e\u888b/\u62b9\u5e03\uff1b`holiday-for-kids`\uff0864\uff09\u91cc\u662f\u513f\u7ae5\u611f\u5b98\u6905\u3001\u5899\u67dc\u3001\u732b\u722c\u67b6\u3001\u6d3e\u5bf9\u9910\u5177\uff1b`fall-wall-mantel`\uff0860\uff09\u91cc\u662f\u5e72\u82b1\uff0830 \u4ef6 Dried Flowers\uff09\u3002\u8fd9\u4e09\u4e2a\u4e0d\u9002\u5408\u300c\u8865\u6587\u6848\u300d\uff0c\u5e94\u91cd\u547d\u540d\u6216\u91cd\u5efa\u89c4\u5219\u3002
3. `holiday-gifts` \u4e0e `seasonal-decor` \u5546\u54c1\u96c6\u5b8c\u5168\u76f8\u540c\uff08746 \u00d7 746\uff09\uff0c\u5374\u662f\u4e24\u4e2a\u9876\u7ea7\u5165\u53e3\u3002\u5408\u5e76\u4f1a\u52a8\u4e3b\u83dc\u5355\uff08\u83dc\u5355\u5df2\u9501\u5b9a\u4e0d\u52a0\u9879\uff0c\u4f46\u51cf\u9879\u9700\u4f60\u786e\u8ba4\uff09\u3002
4. **301 \u4e0d\u80fd\u5355\u7528**\uff1aShopify \u7684 URL redirect \u5bf9\u5df2\u5b58\u5728\u7684 resource \u4e0d\u751f\u6548\uff0c\u8981\u6d88\u91cd\u5fc5\u987b\u5148\u4e0b\u67b6/\u5220\u9664\u96c6\u5408\uff0c\u5c5e\u7834\u574f\u6027\u64cd\u4f5c\uff0c\u672c\u8f6e\u672a\u505a\u3002

**\u4e03\u3001IndexNow \u5bf9\u4e3b\u7ad9\u4e0d\u53ef\u884c**\uff1aShopify \u65e0\u6cd5\u5728 `reewii.com` \u6839\u76ee\u5f55\u6258\u7ba1\u5bc6\u94a5\uff08\u4e3b\u9898\u8d44\u6e90\u53ea\u80fd\u843d\u5728 `cdn.shopify.com`\uff0c\u4e0e\u63d0\u4ea4 host \u4e0d\u540c\u57df\uff0c`api.indexnow.org` \u4f1a\u62d2\uff09\u3002\u5df2\u5c06\u8bd5\u9a8c\u7528\u7684\u5bc6\u94a5\u8d44\u6e90\u4ece\u4e3b\u9898\u5220\u9664\uff08delete 200\uff09\u3002\u4e3b\u7ad9\u6293\u53d6\u4ecd\u9760 sitemap + Bing \u540e\u53f0\uff1b\u955c\u50cf\u7ad9\u7684 IndexNow \u4e0d\u53d7\u5f71\u54cd\u3002

**\u516b\u3001\u9a8c\u6536\u624b\u6bb5\u9650\u5236**\uff1a\u7c7b\u76ee\u9875\u5bf9\u975e\u6d4f\u89c8\u5668\u8bf7\u6c42\u4e00\u5f8b **429**\uff08\u9996\u9875\u53ef\u6293\uff0c\u56e0\u8d70 CDN \u7f13\u5b58\uff09\uff0c\u6240\u4ee5\u7c7b\u76ee\u9875\u9a8c\u6536\u4ee5 **Admin API \u56de\u8bfb** \u4e3a\u51c6\uff1b\u8bf7\u52ff\u628a 429 \u5f53\u6210\u9875\u9762\u5f02\u5e38\u3002

**\u4e5d\u3001\u811a\u672c**\uff08`reewii-open-data\\scripts\\`\uff09\uff1a`audit_collections_content.py`\u3001`sample_big_collections.py`\u3001`fill_collection_copy.py`\u3001`fill_collection_copy_tier2.py`\u3001`sample_tier2_collections.py`\u3001`dup_collections.py`\u3001`collection_desc_uniqueness.py`\u3001`audit_home_internal_links.py`\u3001`inspect_home_sections.py`\u3001`apply_home_data_section.py`\u3001`check_collection_template_desc.py`\u3001`fix_collection_desc_heading.py`\u3001`audit_collection_faq_metafield.py`\u3001`list_collections_missing_faq.py`\u3001`fill_missing_collection_faq.py`\u3001`live_check_home_collections.py`\u3001`dump_home_live.py`\u3001`indexnow_storefront_setup.py`\u3001`remove_indexnow_asset.py`\u3002\u5907\u4efd\uff1a`dist/index.json.bak`\u3001`dist/collection.json.bak`\u3001`dist/collection-copy-plan.json`\u3001`dist/dup-collections.json`\u3001`dist/collection-content.json`\u3001`dist/collection-desc-dup.json`\u3001`dist/home-live.html`\u3002
"""

p = os.path.join(ROOT, u"REEWII-\u5916\u94fe\u53f0\u8d26-2026-12-17.md")
with io.open(p, "a", encoding="utf-8") as f:
    f.write(CH)
print("appended section, file bytes now:", os.path.getsize(p))

CH2 = u"""
---

### \u00a70.7 \u7c7b\u76ee\u9875\u4e0e\u9996\u9875\u5185\u94fe\u5df2\u8865\uff082026-12-19\uff09

- **7 \u4e2a\u9876\u7ea7\u7c7b\u76ee + 2 \u4e2a\u4e8c\u7ebf\u96c6\u5408\uff09\u6b63\u6587\u5df2\u5199\u5165**\uff08104\u2013208 \u8bcd/\u7bc7\uff0c\u542b 4 \u6761\u54c1\u7c7b\u5217\u8868\u4e0e\u6570\u636e\u9875\u5185\u94fe\uff09\uff1bbath / cookware / holiday-gifts / seasonal-decor / kitchen-dining / appliances / automotive-lighting / disposable-cookware / living-room-cozy\u3002
- **\u9996\u9875\u65b0\u589e\u300cSizing and clearance guides\u300d\u677f\u5757**\uff1a12 \u6761\u5185\u94fe\uff0811 \u4e2a\u6570\u636e\u9875 + \u5f00\u653e\u6570\u636e\u96c6\u9875\uff09\uff0c\u5df2\u4e0a\u7ebf\u5e76\u5b9e\u6d4b\u6e32\u67d3\u3002\u9996\u9875\u4e4b\u524d\u5bf9\u6570\u636e\u9875\u96f6\u5bfc\u6d41\u3002
- **\u5168\u7ad9\u6027\u9519\u8bef\u5df2\u4fee**\uff1a\u7c7b\u76ee\u9875\u6b63\u6587\u677f\u5757\u6807\u9898\u88ab\u5199\u6b7b\u4e3a "Bedroom Furniture"\uff0c1,025 \u4e2a\u7c7b\u76ee\u9875\u5168\u90e8\u5f97\u5230\u4fee\u6b63\u3002
- **\u96c6\u5408\u9875 FAQ 1,025/1,025** \u5df2\u9f50\u3002
- \u5f85\u4f60\u5b9a\uff1a5 \u7ec4\u91cd\u590d\u96c6\u5408\u3001`new-year-2027` \u6302\u9519\u5546\u54c1\u3001`paper-towels` / `holiday-for-kids` / `fall-wall-mantel` \u547d\u540d\u4e0e\u5185\u5bb9\u4e0d\u7b26\uff08\u8be6\u89c1\u53f0\u8d26 \u00a736.32 \u516d\uff09\u3002
"""

p2 = os.path.join(ROOT, u"SEO-GEO-\u7f51\u7ad9\u4e0e\u5916\u94fe\u8d44\u4ea7\u603b\u6e05\u5355-2026-12-18.md")
with io.open(p2, "a", encoding="utf-8") as f:
    f.write(CH2)
print("appended master-list section, bytes now:", os.path.getsize(p2))
