import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { gameApi } from '../api/gameApi';
import { useGameStore } from '../store/gameStore';

function HomePage() {
  const navigate = useNavigate();
  const [playerName, setPlayerName] = useState('');
  const [selectedCase, setSelectedCase] = useState(null);
  const { setSessionId, setCaseId } = useGameStore();

  const { data: cases, isLoading } = useQuery({
    queryKey: ['cases'],
    queryFn: gameApi.getCases,
  });

  const handleStartGame = async () => {
    if (!playerName || !selectedCase) {
      alert('请输入玩家名称并选择案件');
      return;
    }

    try {
      const response = await gameApi.startGame(playerName, selectedCase);
      setSessionId(response.session_id);
      setCaseId(response.case_id);
      navigate(`/game/${response.session_id}`);
    } catch (error) {
      console.error('启动游戏失败:', error);
      alert('启动游戏失败，请重试');
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white text-xl">加载中...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <div className="container mx-auto px-4 py-16">
        <div className="max-w-4xl mx-auto">
          {/* 标题 */}
          <div className="text-center mb-12">
            <h1 className="text-5xl font-bold mb-4">🕵️ AI侦探游戏</h1>
            <p className="text-xl text-gray-400">
              通过对话触发线索，揭开案件真相
            </p>
          </div>

          {/* 玩家名称输入 */}
          <div className="mb-8">
            <label className="block text-lg mb-2">玩家名称</label>
            <input
              type="text"
              value={playerName}
              onChange={(e) => setPlayerName(e.target.value)}
              placeholder="输入你的名字"
              className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-blue-500"
            />
          </div>

          {/* 案件选择 */}
          <div className="mb-8">
            <label className="block text-lg mb-4">选择案件</label>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {cases?.map((caseItem) => (
                <div
                  key={caseItem.case_id}
                  onClick={() => setSelectedCase(caseItem.case_id)}
                  className={`p-6 rounded-lg border-2 cursor-pointer transition-all ${
                    selectedCase === caseItem.case_id
                      ? 'border-blue-500 bg-blue-900/20'
                      : 'border-gray-700 bg-gray-800 hover:border-gray-600'
                  }`}
                >
                  <h3 className="text-xl font-bold mb-2">{caseItem.title}</h3>
                  <p className="text-gray-400 mb-3">{caseItem.description}</p>
                  <div className="flex justify-between text-sm">
                    <span className="text-yellow-500">
                      难度: {caseItem.difficulty}
                    </span>
                    <span className="text-gray-500">
                      预计时长: {caseItem.estimated_time}分钟
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* 开始按钮 */}
          <button
            onClick={handleStartGame}
            disabled={!playerName || !selectedCase}
            className="w-full py-4 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed rounded-lg text-xl font-bold transition-colors"
          >
            开始游戏
          </button>

          {/* 游戏特色 */}
          <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="text-4xl mb-2">💬</div>
              <h3 className="font-bold mb-1">对话触发线索</h3>
              <p className="text-sm text-gray-400">
                通过自然对话解锁线索
              </p>
            </div>
            <div className="text-center">
              <div className="text-4xl mb-2">🎭</div>
              <h3 className="font-bold mb-1">多幕剧情</h3>
              <p className="text-sm text-gray-400">
                3幕式推进，逐步揭露真相
              </p>
            </div>
            <div className="text-center">
              <div className="text-4xl mb-2">🤖</div>
              <h3 className="font-bold mb-1">AI驱动</h3>
              <p className="text-sm text-gray-400">
                动态对话，智能回应
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default HomePage;
