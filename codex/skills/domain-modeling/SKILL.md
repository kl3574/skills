---
name: domain-modeling
description: "澄清业务术语、模型边界和反例，维护 GLOSSARY.md、GLOSSARY-MAP.md 和架构决策记录 ADR。仅引用已有术语无需启动建模流程。"
---

# 用场景澄清领域模型

先查项目的领域约定。若根部有 `GLOSSARY-MAP.md`，只进入有关的[限界上下文](https://martinfowler.com/bliki/BoundedContext.html)。否则从根部 `GLOSSARY.md` 与 `docs/adr/` 开始。多上下文还需查局部 ADR。按术语的业务含义和规则划界，代码包数量只作线索。

1. 找出同名异义、同义异名和隐含规则。用现有定义、用户说法与真实调用链相互校验。把当前行为、目标行为和选择理由分开。
2. 用具体边界场景反问模型。例如一笔订单只退了其中一行，订单、退款与发票各自处于什么状态？查证后，仍需用户裁决的冲突交给 [grilling](../grilling/SKILL.md) 逐项处理。
3. 术语确定且允许写入时立即更新[术语表](GLOSSARY-FORMAT.md)。记录领域含义和关系，规格、代码细节和未决猜想各归其处。第一条内容出现时再建文件。
4. 需要保留重大取舍时按 [ADR 规则](ADR-FORMAT.md)处理。回读定义、关系、上下文归属、决策编号和交叉链接。发现代码与旧记录冲突时说明差异，查明原因再调整。
