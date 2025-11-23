import React from 'react';

function StoryPanel({ caseInfo, currentAct }) {
  if (!caseInfo) return null;

  return (
    <div className="bg-gray-800 rounded-lg p-6 shadow-lg">
      <h2 className="text-2xl font-bold text-amber-400 mb-4">
        📖 {caseInfo.title}
      </h2>
      
      {/* 案件背景 */}
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-gray-300 mb-2">案件背景</h3>
        <p className="text-gray-400 leading-relaxed">
          {caseInfo.background}
        </p>
      </div>

      {/* 当前幕信息 */}
      {currentAct && (
        <div className="border-t border-gray-700 pt-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-lg font-semibold text-amber-400">
              第{currentAct.act_number}幕：{currentAct.act_name}
            </h3>
            <span className="text-xs text-gray-500">
              {currentAct.time_period}
            </span>
          </div>
          
          <p className="text-gray-400 mb-4 leading-relaxed">
            {currentAct.description}
          </p>

          {/* 当前目标 */}
          {currentAct.objectives && currentAct.objectives.length > 0 && (
            <div className="bg-gray-900 rounded p-4">
              <h4 className="text-sm font-semibold text-amber-300 mb-2">
                🎯 当前目标
              </h4>
              <ul className="space-y-1">
                {currentAct.objectives.map((objective, index) => (
                  <li key={index} className="text-sm text-gray-400 flex items-start">
                    <span className="text-amber-500 mr-2">•</span>
                    {objective}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* 剧情提示 */}
          {currentAct.narrative_context && (
            <div className="mt-4 p-3 bg-amber-900 bg-opacity-20 border border-amber-700 rounded">
              <p className="text-sm text-amber-200 italic">
                💭 {currentAct.narrative_context}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default StoryPanel;
