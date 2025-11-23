-- Fix the player_progress trigger to use last_played_at instead of updated_at

DROP TRIGGER IF EXISTS update_player_progress_last_played ON player_progress;

CREATE OR REPLACE FUNCTION update_last_played_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_played_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_player_progress_last_played BEFORE UPDATE ON player_progress
    FOR EACH ROW EXECUTE FUNCTION update_last_played_at_column();
