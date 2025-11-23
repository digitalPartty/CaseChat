import React, { useState } from 'react';
import { useGameStore } from '../store/gameStore';
import { Search, Star } from 'lucide-react';

function CluePanel() {
  const { clues } = useGameStore();
  const [selectedClue, setSelectedClue] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');

  const filteredClues = clues.filter((clue) =>
    clue.name?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getClueTypeColor = (type) => {
    const colors = {
      物证: 'text-blue-400',
      证言: 'text-green-400',
      书面证据: 'text-yellow-400',
      环境证据: 'text-purple-400',
    };
    return colors[type] || 'text-gray-400';
  };

  const getImportanceStars = (importance) => {
    return Array(importance)
      .fill(0)
      .map((_, i) => <Star key={i} size={14} fill="currentColor" />);
  };

  return (
    <div className="bg-gray-800 rounded-lg p-6 h-full">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold">📋 线索笔记</h2>
        <div className="text-sm text-gray-400">
          {clues.length} 个线索
        </div>
      </div>

      {/* 搜索框 */}
      <div className="relative mb-4">
        <Search
          className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400"
          size={18}
        />
        <input
          type="text"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          placeholder="搜索线索..."
          className="w-full pl-10 pr-4 py-2 bg-gray-700 border border-gray-600 rounded-lg focus:outline-none focus:border-blue-500"
        />
      </div>

      {/* 线索列表 */}
      <div className="space-y-3 max-h-[calc(100vh-300px)] overflow-y-auto">
        {filteredClues.length === 0 && (
          <div className="text-center text-gray-500 py-8">
            {clues.length === 0 ? (
              <>
                <p className="mb-2">还没有发现线索</p>
                <p className="text-sm">开始调查吧！</p>
              </>
            ) : (
              <p>没有找到匹配的线索</p>
            )}
          </div>
        )}

        {filteredClues.map((clue) => (
          <div
            key={clue.clue_id}
            onClick={() =>
              setSelectedClue(
                selectedClue?.clue_id === clue.clue_id ? null : clue
              )
            }
            className={`p-4 rounded-lg border-2 cursor-pointer transition-all ${
              selectedClue?.clue_id === clue.clue_id
                ? 'border-blue-500 bg-blue-900/20'
                : 'border-gray-700 hover:border-gray-600'
            }`}
          >
            <div className="flex items-start justify-between mb-2">
              <h3 className="font-bold">{clue.name}</h3>
              <div className={`flex ${getClueTypeColor(clue.clue_type)}`}>
                {getImportanceStars(clue.importance)}
              </div>
            </div>

            <div className="text-sm text-gray-400 mb-2">
              类型: <span className={getClueTypeColor(clue.clue_type)}>
                {clue.clue_type}
              </span>
            </div>

            {selectedClue?.clue_id === clue.clue_id && (
              <div className="mt-3 pt-3 border-t border-gray-700">
                <p className="text-sm text-gray-300 whitespace-pre-wrap">
                  {clue.description}
                </p>
                {clue.related_characters && (
                  <div className="mt-2 text-sm">
                    <span className="text-gray-400">相关角色: </span>
                    <span className="text-blue-400">
                      {clue.related_characters.join(', ')}
                    </span>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default CluePanel;
