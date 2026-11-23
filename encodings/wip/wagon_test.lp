%Wagon implementation
%Creates wagon predicats that follow the train x time steps behind



%--------------------------------------------
% TN = Train Number, Train to follow
% WN = Wagon Number, Number in the line
%
% Train is the first element in line (element 0)
% length includes the train head, so that there are length-1 wagons
% Chosen this way, so that wagons follow Train at time-WN steps 
%--------------------------------------------

wagon(TN, WN) :- train(TN), length(TN, L), X = L - 1, WN = 1 .. X.

is_wait(wait).

% K-te movement of the train

move_k(TN, A, T, K) :- 
    action(train(TN), A, T),
    not is_wait(A),
    K = #count {T' : action(train(TN), A', T'), 
    not is_wait(A'), 
    T' <= T}.

nmoves(TN, N) :- train(TN), N = #count { K : move_k(TN, _, _, K)}.

% Wait: All wagons wait
action(wagon(TN,WN), A, T) :-
    wagon(TN, WN),
    action(train(TN), A, T), 
    is_wait(A).

% Move: All wagons act the same as the train
action(wagon(TN,WN), A, T') :-
    wagon(TN, WN),
    move_k(TN, A, _, K),
    move_k(TN, _, T', K + WN).

% Move after train stopped
action(wagon(TN, WN), A, E + (K + WN - N)) :-
    wagon(TN, WN),
    move_k(TN, A, _, K),
    nmoves(TN, N),
    move_k(TN, _, E, N),
    K + WN > N.