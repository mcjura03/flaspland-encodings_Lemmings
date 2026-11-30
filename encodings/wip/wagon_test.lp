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


%--------------------------------------------
% K-te movement of the train
% works like a list of movements
% The list does not include wait actions 
% The wagons follow the train with a delay of WN time steps
%--------------------------------------------

move_k(TN, A, T, K) :- 
    action(train(TN), A, T),
    not is_wait(A),
    K = #count {T' : action(train(TN), A', T'), 
    not is_wait(A'), 
    T' <= T}.

%--------------------------------------------
% Count the number of non-wait movements for a train
%--------------------------------------------
nmoves(TN, N) :- train(TN), N = #count { K : move_k(TN, _, _, K)}.


%--------------------------------------------
% If the train waits, all wagons wait
%--------------------------------------------
action(wagon(TN,WN), A, T) :-
    wagon(TN, WN),
    action(train(TN), A, T), 
    is_wait(A).


%--------------------------------------------
% If the train does not wait, the wagons follow
%--------------------------------------------
action(wagon(TN,WN), A, T') :-
    wagon(TN, WN),
    move_k(TN, A, _, K),
    move_k(TN, _, T', K + WN).

% Move after train stopped

%--------------------------------------------
% If the train has reached its end, the wagons keep moving
%--------------------------------------------
action(wagon(TN, WN), A, E + (K + WN - N)) :-
    wagon(TN, WN),
    move_k(TN, A, _, K),
    nmoves(TN, N),
    move_k(TN, _, E, N),
    K + WN > N.