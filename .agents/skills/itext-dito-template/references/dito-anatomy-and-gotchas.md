# iText DITO `.dito` Anatomy & Verified Quirks (Editor 2.0.5 / SDK 2.4.2)

## Package Layout (ZIP Archive)
```text
project.dito
├── meta.json                  # {"version":"2.0.5","editorVersion":"2.0.5","fingerprint":"<uuid>"}
├── templates/<template-name>  # Extensionless HTML5 documents
├── data/<name>.json           # Sample JSON datasets for Editor preview
└── resources/
    ├── fonts/*.ttf            # Embedded fonts (e.g., Sarabun Regular/Bold/Italic/BoldItalic)
    └── images/*.png|jpg       # Lightweight images (<200 KB recommended)
```

## Core `data-dito-*` Attributes

| Purpose | Markup Pattern |
|---|---|
| Root / Section | `<body data-dito-element="subform">` / `<div data-dito-element="subform" data-dito-name="...">` |
| Page Header / Footer | `<header data-dito-element="page-header" ...>` at start of `<body>`; `<footer data-dito-element="page-footer" ...>` at **end of `<body>`** (right before `</body>`) |
| Page Numbers (SDK PDF) | Inside `@page{ ... @bottom-right { content: "หน้า " counter(page) " / " counter(pages); } }` |
| Rich Text & Binding | `<div data-dito-element="rich-text"><div><span data-dito-bind="customer.name"></span></div></div>` |
| Repeating Table Row | `<tr data-dito-element="table-row" data-dito-bind="items[*]">` with relative child binds (`no`, `description`, `amount`) |
| Repeating Header (Multi-page) | `<thead data-dito-element="table-head">` with `<th data-dito-element="table-cell" scope="col" style="font-weight:inherit">` + CSS targeting `th` (`thead { display: table-header-group; } tr { page-break-inside: avoid; }`) |
| Non-splitting Footer / Pay Slip | `<div data-dito-element="subform" style="page-break-inside:avoid">` |
| Checkbox | `<div data-dito-element="checkbox" data-dito-bind="flag"><input type="checkbox"><label data-dito-element="rich-text">Label</label></div>` |
| QR Code / Code128 Barcode | `<div data-dito-element="barcode" data-dito-bind="val"><object data-dito-element="barcode-view" data-dito-barcode-type="QRCode" style="width:72pt;height:72pt"></object></div>` |
| Calculations (`data-dito-calc`) | `sum({{items[*].amount}})`, `size({{items[*]}})`, `concat({{prefix}}, "-", {{no}})`, `moneyToText({{total}}, 'th-th')`, `numberToText({{n}}, 'en-us')` |

## Conditional Formatting & Visibility JSON

### 1. Reusable Conditional Style (declared in `<head>`)
```html
<meta data-dito-reusable-conditional-style-storage="" data-dito-calculated-style="[{&quot;targetSet&quot;:[{&quot;targets&quot;:[{&quot;target&quot;:&quot;color&quot;,&quot;calculation&quot;:&quot;'rgba(220,38,38,1)'&quot;}],&quot;applyOn&quot;:0},{&quot;targets&quot;:[{&quot;target&quot;:&quot;color&quot;,&quot;calculation&quot;:&quot;'rgba(22,163,74,1)'&quot;}],&quot;applyOn&quot;:1}],&quot;condition&quot;:{&quot;calculation&quot;:&quot;($this == \&quot;PAID\&quot;) ? 1 : 0&quot;,&quot;onError&quot;:false},&quot;meta&quot;:{&quot;styleName&quot;:&quot;status-color&quot;,&quot;conditionTreeMeta&quot;:[null,[{&quot;id&quot;:0,&quot;type&quot;:&quot;text&quot;}]]},&quot;id&quot;:&quot;a1b2c3d4-1111-4222-8333-444455556666&quot;,&quot;type&quot;:&quot;reusableConditionalStyle&quot;}]">
```
Reference on target element:
```html
<span data-dito-bind="invoice.status" data-dito-calculated-style="[{&quot;id&quot;:&quot;a1b2c3d4-1111-4222-8333-444455556666&quot;,&quot;type&quot;:&quot;conditionalStyleReference&quot;}]"></span>
```

### 2. Conditional Visibility (on element)
```html
<div data-dito-element="rich-text" data-dito-calculated-style="[{&quot;type&quot;:&quot;conditionalVisibility&quot;,&quot;meta&quot;:{&quot;conditionId&quot;:&quot;b2c3d4e5-2222-4333-8444-555566667777&quot;,&quot;conditionTreeMeta&quot;:[{&quot;id&quot;:0,&quot;type&quot;:&quot;number&quot;}]},&quot;targetSet&quot;:[{&quot;targets&quot;:[{&quot;target&quot;:&quot;display&quot;,&quot;calculation&quot;:&quot;'none'&quot;}],&quot;applyOn&quot;:false}],&quot;condition&quot;:{&quot;calculation&quot;:&quot;{{summary.discount}} > 0&quot;,&quot;onError&quot;:false}}]">
```

## Common Paper Sizes in `pt` (Safe for Editor 2.0.5)
- **A4 Portrait / Landscape:** `size: A4;` / `size: A4 landscape;`
- **A5 Portrait:** `size: A5;` (`420pt x 595pt`)
- **80mm Thermal POS Receipt (80mm x 185mm):** `size: 227pt 524pt;` (margin `14pt` / `11pt`)
- **Movie Ticket Stub (210mm x 85mm):** `size: 595pt 241pt;` (margin `17pt`)
- **4"x6" Shipping Label (100mm x 150mm):** `size: 283pt 425pt;` (margin `11pt`)
