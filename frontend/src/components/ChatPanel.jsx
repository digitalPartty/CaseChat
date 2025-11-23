import React, { useState, useRef, useEffect } from 'react';
import { useMutation } from '@tanstack/react-query';
import { gameApi } from '../api/gameApi';
import { useGameStore } from '../store/gameStore';
import { Send, Lightbulb } from 'lucide-react';

function ChatPanel({ sessionId }) {
  const [message, setMessage] = useState('');
  const chatEndRef = useRef(null);
  const {
    chatHistory,
    addMessage,
    selectedCharacter,
    selectedScene,
    addClue,
    setCurrentAct,
  } = useGameStore();

  // 发送消息
  const sendMessageMutation = useMutation({
    mutationFn: ({ message, characterId, sceneId }) =>
      gameApi.sendMessage(sessionId, message, characterId, sceneId),
    onSuccess: (data) => {
      // 添加NPC回应到聊天历史
      addMessage({
        type: 'npc',
        content: data.response,
        character: data.character_name,
        emotion: data.emotion,
        timestamp: new Date(),
      });

      // 如果有新线索
      if (data.new_clues && data.new_clues.length > 0) {
        data.new_clues.forEach((clue) => {
          addClue(clue);
          addMessage({
            type: 'system',
            content: `💡 发现新线索：${clue.name}`,
            timestamp: new Date(),
          });
        });
      }

      // 如果幕转换
      if (data.act_changed && data.new_act) {
        setCurrentAct(data.new_act.act_number);
        addMessage({
          type: 'system',
          content: `🎬 进入${data.new_act.act_name}`,
          timestamp: new Date(),
        });
      }
    },
  });

  // 获取提示
  const getHintMutation = useMutation({
    mutationFn: () => gameApi.getHint(sessionId),
    onSuccess: (data) => {
      addMessage({
        type: 'hint',
        content: `💭 提示：${data.hint}`,
        timestamp: new Date(),
      });
    },
  });

  const handleSendMessage = () => {
    if (!message.trim()) return;

    // 添加玩家消息到聊天历史
    addMessage({
      type: 'player',
      content: message,
      timestamp: new Date(),
    });

    // 发送到后端
    sendMessageMutation.mutate({
      message,
      characterId: selectedCharacter?.character_id,
      sceneId: selectedScene?.scene_id,
    });

    setMessage('');
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  // 自动滚动到底部
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory]);

  return (
    <div className="flex flex-col h-full">
      {/* 当前对话对象 */}
      {(selectedCharacter || selectedScene) && (
        <div className="mb-4 p-3 bg-gray-700 rounded-lg">
          {selectedCharacter && (
            <div>
              <span className="text-gray-400">正在与</span>
              <span className="text-blue-400 font-bold ml-2">
                {selectedCharacter.name}
              </span>
              <span className="text-gray-400 ml-2">对话</span>
            </div>
          )}
          {selectedScene && (
            <div>
              <span className="text-gray-400">正在调查</span>
              <span className="text-green-400 font-bold ml-2">
                {selectedScene.name}
              </span>
            </div>
          )}
        </div>
      )}

      {/* 聊天历史 */}
      <div className="flex-1 overflow-y-auto mb-4 space-y-3">
        {chatHistory.length === 0 && (
          <div className="text-center text-gray-500 mt-8">
            <p className="text-lg mb-2">开始你的调查</p>
            <p className="text-sm">
              选择一个角色对话，或者调查场景
            </p>
          </div>
        )}

        {chatHistory.map((msg, index) => (
          <div
            key={index}
            className={`flex ${
              msg.type === 'player' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-[80%] rounded-lg p-3 ${
                msg.type === 'player'
                  ? 'bg-blue-600'
                  : msg.type === 'system'
                  ? 'bg-yellow-600/20 border border-yellow-600'
                  : msg.type === 'hint'
                  ? 'bg-purple-600/20 border border-purple-600'
                  : 'bg-gray-700'
              }`}
            >
              {msg.character && (
                <div className="text-sm text-gray-300 mb-1">
                  {msg.character}
                  {msg.emotion && (
                    <span className="ml-2 text-xs text-gray-400">
                      [{msg.emotion}]
                    </span>
                  )}
                </div>
              )}
              <div className="whitespace-pre-wrap">{msg.content}</div>
              <div className="text-xs text-gray-400 mt-1">
                {msg.timestamp.toLocaleTimeString()}
              </div>
            </div>
          </div>
        ))}
        <div ref={chatEndRef} />
      </div>

      {/* 输入区域 */}
      <div className="flex gap-2">
        <button
          onClick={() => getHintMutation.mutate()}
          disabled={getHintMutation.isPending}
          className="px-4 py-2 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-700 rounded-lg transition-colors"
          title="获取提示"
        >
          <Lightbulb size={20} />
        </button>
        <textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder={
            selectedCharacter
              ? `向${selectedCharacter.name}提问...`
              : selectedScene
              ? `调查${selectedScene.name}...`
              : '选择角色或场景开始调查...'
          }
          className="flex-1 px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg focus:outline-none focus:border-blue-500 resize-none"
          rows="2"
        />
        <button
          onClick={handleSendMessage}
          disabled={!message.trim() || sendMessageMutation.isPending}
          className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed rounded-lg transition-colors"
        >
          <Send size={20} />
        </button>
      </div>
    </div>
  );
}

export default ChatPanel;
