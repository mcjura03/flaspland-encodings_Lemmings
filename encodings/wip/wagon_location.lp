%Definitions
%--------------------------------------------------------
is_forward(move_forward).
is_right(move_right).
is_left(move_left).
is_wait(wait).

right_turn(n,e).
right_turn(e,s).
right_turn(s,w).
right_turn(w,n).

left_turn(n,w).
left_turn(w,s).
left_turn(s,e).
left_turn(e,n).

exit_dir(C, D, D') :- cell(C, T), transition(T, (D, D')).

has_action(wagon(TN, WN), T) :- action(wagon(TN, WN), _, T).
wagon_end(wagon(TN, WN), E) :- wagon(TN, WN), E = #max { T : action(wagon(TN, WN), _, T) }.
%--------------------------------------------------------

%TN/WN = Train/Wagon Number, C = Cell(x,y), T = Time, D = Direction
%start_wagon(wagon(TN, WN), C, D, T + WN) :- wagon(TN, WN), start(TN, C, T, D).

%First cell of the wagon
%wagon_drive(wagon(TN, WN), C, D, T) :- start_wagon(wagon(TN, WN), C, D, T).


%First move of the wagon only activates it on the start cell (in other words ignores the first move of action)
move_before(wagon(TN, WN), T) :-
    action(wagon(TN, WN), A, T1),
    not is_wait(A),
    action(wagon(TN, WN), _, T), 
    T1 < T.

first_move(wagon(TN, WN), T) :-
    action(wagon(TN, WN), A, T),
    not is_wait(A),
    not move_before(wagon(TN, WN), T).

wagon_drive(wagon(TN, WN), C, D, T + 1) :-
    first_move(wagon(TN, WN), T),
    start(TN, C, _, D).



%move forward and in straight line, if possible
wagon_drive(wagon(TN, WN), C', D, T+1) :- 
    wagon_drive(wagon(TN, WN), C, D, T),
    action(wagon(TN, WN), A, T),
    is_forward(A),
    exit_dir(C, D, D),
    connected(C, D, C').

%move forward and turn
wagon_drive(wagon(TN, WN), C', D', T+1) :- 
    wagon_drive(wagon(TN, WN), C, D, T),
    action(wagon(TN, WN), A, T),
    is_forward(A),
    not exit_dir(C, D, D),
    #count{ D2 : exit_dir(C, D, D2)} = 1,
    exit_dir(C, D, D'),
    connected(C, D', C').

%move right
wagon_drive(wagon(TN, WN), C', D', T+1) :-
    wagon_drive(wagon(TN, WN), C, D, T),
    action(wagon(TN, WN), A, T), 
    is_right(A),
    right_turn(D, D'),
    exit_dir(C, D, D'),
    connected(C,D',C').
    
%move left
wagon_drive(wagon(TN, WN), C', D', T+1) :-
    wagon_drive(wagon(TN, WN), C, D, T),
    action(wagon(TN, WN), A, T), 
    is_left(A),
    left_turn(D, D'),
    exit_dir(C, D, D'),
    connected(C, D', C').

%wait
wagon_drive(wagon(TN, WN), C, D, T+1) :-
    wagon_drive(wagon(TN, WN), C, D, T),
    action(wagon(TN, WN), A, T),
    is_wait(A).

%No action
wagon_drive(wagon(TN, WN), C, D, T+1) :-
    wagon_drive(wagon(TN, WN), C, D, T),
    not has_action(wagon(TN, WN), T),
    wagon_end(wagon(TN, WN), E),
    T < E.

%Output to wagon_cell/3
wagon_cell(W, C, T) :- wagon_drive(W, C, _, T).

% Safety constraints: Only one cell per wagon at a time
:- wagon_cell(W,C1,T), wagon_cell(W,C2,T), C1 != C2.

%#show wagon_cell/3.