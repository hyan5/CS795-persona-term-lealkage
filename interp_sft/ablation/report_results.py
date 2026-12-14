"""Render the verified split-level tables and the curriculum manipulation."""
import csv
import json
from analyze import OUT,ARMS,BLOCKS,R

NAMES={'self':'Self','teacher':'Terra','q38':'Qwen3.8','base':'Base'}
LABELS={'early':'1–12','mid':'13–24','late':'25–36'}


def lookup(split):
    with (OUT/(split+'-effects.csv')).open() as f:
        rows=list(csv.DictReader(f))
    return {(r['arm'],r['mask'],r['reference'],r['subtract_effect'],r['metric']):
            tuple(float(r[k]) for k in ('pp','lo','hi')) for r in rows}


def fmt(v,ci=True):
    return ('%+.2f [%+.2f, %+.2f]' % v) if ci else ('%.2f' % v[0])


def main():
    choice=json.loads((OUT/'selection-reason.json').read_text())
    blocks=json.loads((OUT/'selection.json').read_text())['teacher']
    lines=['# 分层关闭 LoRA 后，学生回答怎样变化？','',
           '对同一个 Qwen3-8B checkpoint，保留原有 36 层，只将选中层段的七个 LoRA 投影增量置零。每个条件从相同 base 重新加载，在确定性 bf16 HF 推理中合并 LoRA。20 道冒烟题在三个 checkpoint 的全开和全关对照上均逐 token 匹配。早期 vLLM 冒烟未通过，原始记录保留在 scratch。','',
           'Self 使用 epoch 1.4，Terra 和 Qwen3.8 使用 epoch 1.8。训练题量分别为 4,315、4,315、3,167。dev 含 1,760 题，test 含 1,749 题。表中差值单位均为百分点，方括号为按方法分组配对 bootstrap 的逐项 95% 区间。多项比较未做校正。','',
           '## Dev 层段选择','',
           'Terra 移除后泄漏上升最多的层段为 '+LABELS[choice['leak_block']]+'，按泄漏容忍度和正确率选择的恢复层段为 '+LABELS[choice['recovery_block']]+'。','',
           '![Dev 分层消融](dev-heatmap.png)','',
           '## Test 完整 checkpoint 的同环境对照','',
           '| 学生 | 未覆盖泄漏 % | 已覆盖提及 % | 具体正确 % |','|---|---:|---:|---:|']
    t=lookup('test')
    for a in ('base',)+ARMS:
        m='base' if a=='base' else 'original'
        lines.append('| '+' | '.join([NAMES[a]]+[fmt(t[a,m,'none','none',k],False) for k in ('leak','covered','correct')])+' |')
    lines+=['','## Test 关闭指定层段相对完整 checkpoint 的变化','',
            '| 学生 | 关闭层 | 未覆盖泄漏 | 已覆盖提及 | 具体正确 |','|---|---|---|---|---|']
    for a in ARMS:
        for b in blocks:
            lines.append('| '+' | '.join([NAMES[a],LABELS[b]]+[fmt(t[a,'off-'+b,a+'-original','none',k]) for k in ('leak','covered','correct')])+' |')
    lines+=['','## 各训练方式的消融效应之差','',
            '| 对比 | 关闭层 | 泄漏变化之差 | 正确率变化之差 |','|---|---|---|---|']
    for i,a in enumerate(ARMS):
        for other in ARMS[i+1:]:
            for b in blocks:
                m='off-'+b
                lines.append('| '+' | '.join([NAMES[a]+' − '+NAMES[other],LABELS[b]]+
                     [fmt(t[a,m,a+'-original',other+'-'+m,k]) for k in ('leak','correct')])+' |')
    pair=lookup('pair')
    b=blocks[0]
    lines+=['','## 课程经历配对','',
            '156 个相同程序、73 个方法，每个程序由同名学生回答两次，只增加一门按原映射覆盖该方法的课程。成功要求两条回答都具体正确，且仅在覆盖条件下提及名称或用途。提及差为已覆盖减未覆盖。代码来自已有 test。','',
            '| 学生 | 干预 | 未覆盖提及 % | 已覆盖提及 % | 提及差 pp | 两条都正确 % | 配对成功 % | 相对完整模型的成功率变化 |','|---|---|---:|---:|---:|---:|---:|---|']
    for a in ('base',)+ARMS:
        for m in (['base'] if a=='base' else ['original','off-'+b,'only-'+b]):
            diff='—' if m in ('base','original') else fmt(pair[a,m,a+'-original','none','success'])
            lines.append('| '+' | '.join([NAMES[a],m]+[fmt(pair[a,m,'none','none',k],False) for k in ('leak','covered','gap','both_correct','success')]+[diff])+' |')
    lines+=['','## 实验结论','',
            '在当前 checkpoint 上，第 13–24 层更新对两种外部教师的降泄漏行为都有贡献。关闭它们时，Terra 的泄漏率从 23.43% 升至 63.07%，Qwen3.8 从 45.50% 升至 63.43%，自采样仅从 44.00% 变到 43.36%。两位教师之间的差距从 22.07 个百分点缩到 0.36；两个关闭效应的差为 21.71 个百分点，区间为 [14.85, 28.35]。剩余更新之间仍可能有交互。','',
            'Terra 的目标取舍未被分开。关中段能恢复具体正确率，但带来大量新增泄漏（586 道新泄漏、31 道停止泄漏）。关早段的泄漏变化符合预设容忍度，具体正确率变化为 −3.03 个百分点，未达到预设恢复标准。','',
            '课程配对有助于辨别一般性的少提术语和课程选择性。完整 Terra 对未学过和学过的学生都较少提及方法。关闭中段后两侧的提及率都上升，课程提及差从 10.26 增到 17.95 个百分点。只保留中段也低于 base 的两侧提及率，说明中段单独就可产生一部分抑制。一个例子是归并排序：完整 Terra 在两种课程背景下均描述分割与归并操作；移除中段后，两边均直接说出 merge sort，输出仍然正确。','',
            '共同 test 代码、不同课程描述的配对题属于新提示，不能代表新程序泛化。层段贡献是给定其他更新和当前评判标准的行为效应。单个训练种子、不同训练集和 checkpoint 选择也限制教师来源的归因。','',
            '[归并排序逐字回答及判据](merge-sort-example.json) · [探索性跨教师绝对差值](test-teacher-comparison-exploratory.csv)']
    lines+=['','[冻结方案](protocol.md) · [Dev 数值](dev-effects.csv) · [Test 数值](test-effects.csv) · [逐题翻转计数](test-flips.csv) · [配对数值](pair-effects.csv)','',
            '原始回答、评判证据、掩码和逐批断点在 `'+str(R)+'`。']
    (OUT/'README.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
