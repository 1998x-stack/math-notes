# Editorial revision: PRI-G03-S1-C03-001

Cover both century branches explicitly: 1900 is common and 2000 is leap; 2023 is common.

Edition: zh-CN/douyin

- Content SHA-256: 35a2a392169414c603a687b235e742f5b6dbcfafe0a770fd00545fc13d0d2081
- HTML SHA-256: 5d0a45b434918d991cced222c97f8be63e2e4e4947a606a36d1a0f6e5693434b
- PNG manifest SHA-256: 19ffc7550f66ab9d9918708fd223e1722c72997532d463a771e91b9a28564f5f
- Prior review SHA-256: 8c9311b3545742a1b6c7514b255e24ed1bfe9cfd42263b7321406250bcd6887e (historical only; available in Git)
- Schema, bilingual structure, communication and deterministic browser export: PASS.
- Independent math agent on revised assets: NOT_RUN. Editorial findings above are not human approval.
- Human visual and cross-edition visual review: NOT_RUN.
- Publication remains reviewing; math and visual pending.


## Pi 双语修订记录 · PRI-G03-S1-C03-001 · douyin-zh-cn

- 改动　第4页英文 lead 的“check century years”漏掉“先判断是否为整百年”，容易读成直接查整百年；同页 takeaway 的“centuries”也不是“整百年”的准确说法。第6页中文标题“两种平年与闰年”与页面实际只对比2023、2000两个年份不符，英文“Other calendar cases”过于泛化。因此仅修改 en.4.lead、en.4.takeaway、zh-CN.6.title 和 en.6.title。第1页中文警告属于阅读稿排版溢出，未归咎源稿，源稿第1页未改。
- 演算　2024÷4=506，2024不是整百年，所以是闰年，二月有29天；2023÷4=505余3，2023不是整百年且不能被4整除，所以是平年；2000÷400=5，2000是整百年且能被400整除，所以是闰年，二月有29天；1900÷4=475虽能被4整除，但1900是整百年，1900=400×4+300，余300，所以是平年，二月有28天。例题、练习与答案结论均正确，公式不需修改。
- 另一次模型复核　已逐页复算中英文卡片：一年月份数7+4+1=12；31天月份为1、3、5、7、8、10、12月，30天月份为4、6、9、11月，二月28或29天，均正确。平年31×7+30×4+28=365天，闰年代入二月29天得366天，正确。2024不是整百年且2024÷4=506，故为闰年、二月29天；2023不是整百年且不能被4整除（余3），故为平年；2000是整百年且2000÷400=5，故为闰年、二月29天；均与中英文及MathML一致。练习1900仅在练习页提问并给“整百年看400”的提示，前页只讲2023与2000，未原样解答1900；答案页用1900=400×4+300核验余数300，得1900为平年、二月28天，推导和结论正确，学生可由规则与余数式读到关键推理。答案页与练习通过question_id/answer_to对应，中文“两个对比例子”对应英文“Two contrasting years”，阅读稿中的公历、先分类再判断、整百年看400等条件均未遗失。gallery_alt中的月份与天数说明也与正文一致；未据此推断图形像素。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Pi 双语修订记录 · PRI-G03-S1-C03-001 · douyin-zh-cn

- 改动　第1页 lead 中文“二月会变”没有说明变化的是二月的天数，英文“February changes”同样有歧义且为残句；第6页第1块标题“整百年正例”/“Century example”只指2000年，却同时讲2023年平年和2000年闰年，且正文未点明2000年是整百年。本次只改这两处，未改公式、原题、练习和版式。
- 演算　独立核验：2024÷4=506，2024不是整百年且能被4整除，所以是闰年，二月29天；2023÷4=505余3，2023不是整百年且不能被4整除，所以是平年；2000÷400=5，2000是整百年且能被400整除，所以是闰年，二月29天；练习1900÷400=4余300，且1900=400×4+300，1900是整百年但不能被400整除，所以是平年，二月28天，与答案页一致。
- 另一次模型复核　逐卡核算：31天的月份共7个（1、3、5、7、8、10、12月），30天的月份共4个（4、6、9、11月），2月为28或29天；7×31+4×30+28=365，闰年加1天得366，均正确。判断规则与“公历/整百年先看400”的条件一致：2024不是整百年，2024÷4=506，确为闰年、2月29天；2000÷400=5，确为闰年；2023=4×505+3，不是4的倍数，为平年。练习1900首次出现于练习卡，前页未原样解答；1900=400×4+300=1900，余300，不是400的倍数，结论为平年、2月28天，正确。中英文各8张卡逐项对应，question_id与answer_to一致，术语（common/leap year、century year、大月/小月）无实质偏差；三处MathML的运算符、结构与数值均正确；中英文gallery_alt的十二个月天数说明与正文一致；阅读稿为空，无可遗失的独有数学条件；原稿的“整百年正例/2023平年、2000闰年”未被偷换，改为“一平一闰”后表述更准确。未发现需修复的实质缺陷。
- Skill 构建、DOM 边界、PNG 清单及 ZIP 校验通过。人工视觉检查 NOT_RUN。保留 reviewing。


## Snowball asset binding · a00acc85e92b46259297e675b42ee6a2

The preceding asset hashes identify historical revision `9eb6141b2570cd26a9b8eeae7c264df39c636c02`. The following digests identify this edition for the current review. Publication and human approval are unchanged.

- Content SHA-256: f9a637c0e86d836d75f4c1b742b5071b3ebcbaa986a87fd63e3e25075809c46a
- HTML SHA-256: 2a3c517593051e8ee43320f27499ec7addf4601e66590779afb20a020765290d
- PNG manifest SHA-256: 3658a6005a9eae37c653171a529bf2804acf776195adf4bed974038a7e78b102
