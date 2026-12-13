% Use with wagon_location.lp or another encoding that defines wagon_cell/3

% Wagon Wagon collisions

% Vertex collisions
:-  wagon_cell(wagon(TN, WN), C, T), 
    wagon_cell(wagon(TN', WN'), C, T), 
    TN < TN'.

% Edge collisions
:-  wagon_cell(wagon(TN, WN), C, T), 
    wagon_cell(wagon(TN', WN'), C', T+1), 
    wagon_cell(wagon(TN, WN), C', T+1), 
    wagon_cell(wagon(TN', WN'), C, T), 
    TN < TN'.

% Wagon Train collisions

% Vertex collisions
:-  wagon_cell(wagon(TN, WN), C, T), 
    drive(Z, C, T).

% Edge collisions
:-  wagon_cell(wagon(TN, WN), C, T),
    wagon_cell(wagon(TN, WN), C', T+1),
    drive(Z, C', T),
    drive(Z, C, T+1).