use flaskdb;

set @pID = 25070;

delete t, msg from case_details_message as t join message as msg on msg.id = t.id where msg.playerID = @pID; 
delete t, msg from case_selected_message as t join message as msg on msg.id = t.id where msg.playerID = @pID; 
delete t, msg from game_mode_message as t join message as msg on msg.id = t.id where msg.playerID = @pID; 
delete t, msg from play_game_message as t join message as msg on msg.id = t.id where msg.playerID = @pID; 
delete t, msg from power_up_message as t join message as msg on msg.id = t.id where msg.playerID = @pID; 
delete t, msg from time_stats_message as t join message as msg on msg.id = t.id where msg.playerID = @pID; 
delete t, msg from word_send_message as t join message as msg on msg.id = t.id where msg.playerID = @pID; 
delete t, msg from word_validation_message as t join message as msg on msg.id = t.id where msg.playerID = @pID; 
