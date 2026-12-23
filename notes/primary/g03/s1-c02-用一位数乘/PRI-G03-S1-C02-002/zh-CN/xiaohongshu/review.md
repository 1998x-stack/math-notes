# Editorial revision: PRI-G03-S1-C02-002

Show the actual carry above the tens column; write the final hundreds digit in the product, not as another pending carry. Include a no-carry contrast.

Edition: zh-CN/xiaohongshu

- Content SHA-256: 997e8a77a430b2e5fa3badc9c25d8ae0e6c95e0da6e4fea707195df59baa249e
- HTML SHA-256: 76de02efc23d6bfc3de78db19d08cefb259630462acefc9473b5a8df957ed9f9
- PNG manifest SHA-256: bc5ee5388169b9cc0369e7767ac159cb3e8621c9fbd3707ca8fbd0336949cb53
- Prior review SHA-256: 803bd35269e17e9126692712a4c6e1e0494acd56009d77d6d0adc67af3efac10 (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G03-S1-C02-002 · xhs-zh-cn

- 改动　第7页源稿标题为“三步检查/Three-step check”，但该页只有“对齐”“进位”两个检查区块，阅读稿也将其呈现为“第一步/第二步”，标题与结构不符；改为不限定步数的“方法回顾/Method recap”。同页英文第2块“After each digit, add the carried number.”漏译中文“每一位乘完”中的乘法动作，易被读成不乘就直接加进位；补为“Multiply each digit, then add any carry from the lower place.”。其余页面计算、练习与答案核验无误，未改公式、数值或练习。
- 演算　独立核算：8×4=32，故个位写2、向十位进3；28×4=(20+8)×4=80+32=112，竖式中个位8×4=32写2进3，十位2×4+3=11，写1向百位进1，得112。36×4=(30+6)×4=120+24=144，个位6×4=24写4进2，十位3×4+2=14，写4向百位进1，得144；练习答案144正确。23×3=(20+3)×3=60+9=69，个位3×3=9、十位2×3=6均不满10，不进位，对比正确。
- 另一次模型复核　核算：8×4=32，个位写2、向十位进3；28×4中8×4=32写2进3，2×4+3=11写1进1，得112，竖式MathML各行数字与进位3的位置均吻合；23×3的3×3=9、2×3=6均不满10，得不进位结果69；练习36×4在前页只给题，下一页解答6×4=24写4进2、3×4+2=14写4进1，得144，进位2与竖式一致。边界核算如12×5=60、25×4=100，均按“满10/10 or more”进位，规则在中英文中一致；不进位反例23×3也与“below 10”一致。中英文、阅读稿对32＝3个十＋2个一及进位位置的说明一致；gallery_alt对32的数学描述正确（不据此确认图像）。阅读稿仅补充分解与进位提醒，未丢失解题所需关键推理，练习未被前页原样解答。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。
