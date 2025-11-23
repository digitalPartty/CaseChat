import React, { useState, useEffect, useRef } from 'react';
import { useParams } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import { gameApi } from '../api/gameApi';
import { useGameStore } from '../store/gameStore';
import ChatPanel from '../components/ChatPanel';
import CluePanel from '../components/CluePanel';
import CharacterPanel from '../components/CharacterPanel';
import ScenePanel from '../components/ScenePanel';
import StoryPanel from '../components/StoryPanel';

function GamePage() {
  const { sessionId } = useParams();
  const {
    caseId,
    currentAct,
    setCurrentAct,
    setClues,
    setCharacters,
    setScenes,
    addClue,
    addMessage,
  } = useGameStore();

  const [activeTab, setActiveTab] = useState('chat');

  // 获取游戏进度
  const { data: progress } = useQuery({
    queryKey: ['progress', sessionId],
    queryFn: () => gameApi.getProgress(sessionId),
    refetchInterval: 5000, // 每5秒刷新一次
  });

  // 获取线索
  const { data: clues } = useQuery({
    queryKey: ['clues', sessionId],
    queryFn: () => gameApi.getClues(sessionId),
    refetchInterval: 5000,
  });

  // 获取角色
  const { data: characters } = useQuery({
    queryKey: ['characters', caseId, currentAct],
    queryFn: () => gameApi.getCharacters(caseId, currentAct),
    enabled: !!caseId,
  });

  // 获取场景
  const { data: scenes } = useQuery({
    queryKey: ['scenes', caseId, currentAct],
    queryFn: () => gameApi.getScenes(caseId, currentAct),
    enabled: !!caseId,
  });

  // 更新store
  useEffect(() => {
    if (progress) {
      setCurrentAct(progress.current_act_number);
    }
  }, [progress, setCurrentAct]);

  useEffect(() => {
    if (clues) setClues(clues);
  }, [clues, setClues]);

  useEffect(() => {
    if (characters) setCharacters(characters);
  }, [characters, setCharacters]);

  useEffect(() => {
    if (scenes) setScenes(scenes);
  }, [scenes, setScenes]);

  if (!progress) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-white text-xl">加载游戏中...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      {/* 顶部信息栏 */}
      <div className="bg-gray-800 border-b border-gray-700 px-6 py-4">
        <div className="container mx-auto flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold">{progress.case_title}</h1>
            <p className="text-gray-400">{progress.act_name}</p>
          </div>
          <div className="flex gap-6">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-500">
                {clues?.length || 0}
              </div>
              <div className="text-sm text-gray-400">线索</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-500">
                {progress.current_act_number}
              </div>
              <div className="text-sm text-gray-400">当前幕</div>
            </div>
          </div>
        </div>
      </div>

      {/* 主要内容区 */}
      <div className="container mx-auto px-4 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* 左侧：聊天/角色/场景 */}
          <div className="lg:col-span-2">
            {/* 标签切换 */}
            <div className="flex gap-2 mb-4">
              <button
                onClick={() => setActiveTab('chat')}
                className={`px-6 py-2 rounded-lg font-medium transition-colors ${
                  activeTab === 'chat'
                    ? 'bg-blue-600'
                    : 'bg-gray-800 hover:bg-gray-700'
                }`}
              >
                💬 对话
              </button>
              <button
                onClick={() => setActiveTab('characters')}
                className={`px-6 py-2 rounded-lg font-medium transition-colors ${
                  activeTab === 'characters'
                    ? 'bg-blue-600'
                    : 'bg-gray-800 hover:bg-gray-700'
                }`}
              >
                👥 角色
              </button>
              <button
                onClick={() => setActiveTab('scenes')}
                className={`px-6 py-2 rounded-lg font-medium transition-colors ${
                  activeTab === 'scenes'
                    ? 'bg-blue-600'
                    : 'bg-gray-800 hover:bg-gray-700'
                }`}
              >
                🏛️ 场景
              </button>
              <button
                onClick={() => setActiveTab('story')}
                className={`px-6 py-2 rounded-lg font-medium transition-colors ${
                  activeTab === 'story'
                    ? 'bg-blue-600'
                    : 'bg-gray-800 hover:bg-gray-700'
                }`}
              >
                📖 剧情
              </button>
            </div>

            {/* 内容面板 */}
            <div className="bg-gray-800 rounded-lg p-6 min-h-[600px]">
              {activeTab === 'chat' && <ChatPanel sessionId={sessionId} />}
              {activeTab === 'characters' && <CharacterPanel />}
              {activeTab === 'scenes' && <ScenePanel />}
              {activeTab === 'story' && (
                <StoryPanel 
                  caseInfo={{
                    title: progress.case_title,
                    background: progress.case_background || '在一个阴雨绵绵的夜晚，庄园主人被发现死在灵堂中。所有人都有嫌疑，而真相隐藏在层层迷雾之中。'
                  }}
                  currentAct={{
                    act_number: progress.current_act_number,
                    act_name: progress.act_name,
                    description: progress.act_description,
                    objectives: progress.objectives || [],
                    time_period: progress.time_period || '',
                    narrative_context: progress.narrative_context || ''
                  }}
                />
              )}
            </div>
          </div>

          {/* 右侧：线索面板 */}
          <div className="lg:col-span-1">
            <CluePanel />
          </div>
        </div>
      </div>
    </div>
  );
}

export default GamePage;
