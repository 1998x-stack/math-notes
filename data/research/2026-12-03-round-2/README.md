# 第二轮目录深化与质量审查

基线为 PR #4 合并后的 934 条。新增 22 条（16 条跨教材补充、6 条 Cambridge 9709 细分），修正 6 条存量 9709。所有新增仍为待创作/待数学审核，保留原始来源、既有 ID 及物理路径；132 个新版本槽位只包含占位。

## 来源与选题方法

- [教育部 2022 义务教育课程标准](https://www.moe.gov.cn/srcsite/A26/s8001/202204/t20220420_619921.html)：数与运算、几何测量、统计与综合实践的广义依据；未核定具体教材年级。
- [教育部 2020 高中课标](https://www.moe.gov.cn/srcsite/A26/s8001/202006/t20200603_462199.html)：历史参考；2025 修订原件及上海具体教材章节尚待核对，不宣称现行课标逐条映射。
- [Cambridge 9709 2026–2027 v5](https://www.cambridgeinternational.org/Images/697427-2026-2027-syllabus.pdf)：检查印刷页 19、26、28–30、38、40；新增判别式、不等式、重复线性因子部分分式、对数型积分、垂足及共轭根，作为独立教学拆分。P2 与 P3 是不同考试路线，不设置 P2 为 P3 的必修前置。
- [Cambridge Further Mathematics 9231](https://www.cambridgeinternational.org/programmes-and-qualifications/cambridge-international-as-and-a-level-mathematics-further-9231/) 与 [Pearson Edexcel IAL](https://qualifications.pearson.com/en/qualifications/edexcel-international-advanced-levels/mathematics-2018.html)：识别为后续独立课程体系，不能混入当前 9709。

## 检查与限制

已读取回写后的五个扩展分片，核对 22 个新增 ID，重建受影响的 CSV/JSONL 派生视图及统计，建立真实 Git 占位。未在本地执行全目录 Python、浏览器或 Pages 构建；需由 CI/本地复核。详细新增 ID 和修正理由见 [audit.json](audit.json)。历史研究快照不改写。
