// 第三版剪影：装备取自标准三维模型的正侧投影，步兵、利根级、B1、75 炮按尺寸手绘
if(typeof SM!=='undefined')for(const k in SM){const m=SM[k];S[k]=[1000,m.h,`<path fill-rule="evenodd" d="${m.s}"/>`,0];S[k+'_l']=[1000,m.h,`<path fill-rule="evenodd" d="${m.l}"/>`,0]}
