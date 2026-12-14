# 离线 HTML 评审报告

默认写入系统临时目录下的唯一私有文件 `architecture-review-<timestamp>.html`。用户指定位置优先。把 CSS、图例与 SVG 放进文件，打开时无需联网。对来自仓库的文件名、文本和属性值做 HTML 转义。不要嵌入仓库脚本或外部可执行资源。

## 一张候选卡的可运行示例

替换项目、时间、证据和示例内容。每个候选一个 `article`，唯一标题。优先在真实调用上展示一个规则如何从多处集中到一处。小屏时按阅读顺序堆叠。

```html
<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>订购项目 · 架构评审</title>
<style>
*{box-sizing:border-box}
body{margin:0 auto;padding:clamp(16px,4vw,52px);max-width:68rem;background:#faf9f6;color:#182b34;font:1rem/1.65 system-ui,sans-serif;overflow-wrap:anywhere}
header,footer{padding-block:1rem;border-block-start:3px solid #184b48}
article{margin-block:1rem 2rem;padding:clamp(14px,3vw,32px);background:white;border:1px solid #cdd9d6;border-radius:14px;break-inside:avoid}
h1,h2,h3,p{margin:0 0 .65rem}h1{font-size:clamp(1.55rem,4vw,2.3rem)}
small{color:#366660;font-weight:650}code{font-size:.94em}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem;margin:1rem 0}
figure{margin:0;padding:1rem;background:#f1f5f4;border-radius:10px}
figcaption{font-weight:650}figure p{padding:.55rem;border:1px solid #78918d;border-radius:5px;margin:.6rem auto 0}
.deep{background:#184b48;color:white}.seam{border-style:dashed}
@media(max-width:40rem){.pair{grid-template-columns:1fr}}
@media print{body{background:white}.deep{color:#111;background:white}}
</style>
<main>
<header><small>订购项目 · 示例日期 2026-01-01</small><h1>把整单计价规则放在哪里</h1>
<p>虚线框表示公共接口，深色框表示集中维护的实现。</p></header>
<article>
<small>优先考虑 · 进程内依赖</small>
<h2>报价与结算共用整单计价</h2>
<p>示例位置 <code>checkout/quote</code> 与 <code>checkout/invoice</code></p>
<div class="pair">
<figure><figcaption>当前 · 两处自行计算</figcaption>
<p>报价 → 按件舍入</p><p>结算 → 整单舍入</p></figure>
<figure><figcaption>建议 · 一个公共入口</figcaption>
<p class="seam">报价与结算 → 计算订单总价</p><p class="deep">门槛判断和整单舍入</p></figure>
</div>
<p>同一订单可能出现两个价格。集中规则后可用同一组临界值验证两个调用方。</p>
<p>迁移前先确认两种舍入方式是否代表有意区分的业务契约。</p>
</article>
<footer><h2>首选与下一步</h2><p>先用一笔会产生零头的订单对照两处结果。若契约不同，保留各自规则。</p></footer>
</main>
</html>
```

## 图与证据

- 推荐强度分为 `Strong`、`Worth exploring`、`Speculative`，配文字解释。标出依赖类别、实际文件和位置。颜色仅作辅助。
- 依赖图适合展示反向依赖和泄漏路径。调用树适合展示跳转层数。剖面图适合显示调用方需理解的规则。用内联 SVG 时设置 `viewBox`、可访问标题和文字摘要。图中箭头方向与调用或数据方向保持一致。
- 每项各写一句问题、责任变化和可验证的预期收益。独立列出风险与 ADR 冲突。结尾给出优先处理的一项和能改变建议的证据。

检查离线加载、标题层级、转义、长路径、两种屏宽和前后图的阅读顺序。无法实际渲染时说明仅做了静态检查。
