% Length.lp, connecting trains to simulate Length
%
% Input: length(T,L), with T as a train and L as the lenth as an integer
%
% A train of lenth L is always composed of L agents, whereas an agent T is
% the locomotive and L-1 wagons with an index I are following I cells
% behind the locomotive
%
% Index: 
%   T -> train
%   W -> wagon
%   L -> length
%   I -> wagon position (index)
%   NW -> number of wagons
%   NL -> number of train heads/locomotives
%   S -> timestep
%   P -> position
%   X -> total number of agents
%   Y -> total number of wagons
%   P -> position
%   E -> end-position
%   C -> cell

% Locomotives get ids from 0 to NL-1, followed by wagons per train
wagons(T,L-1) :- length(T,L), L > 1.

% Exactly NL agents are locomotives
locomotive(X-Y) :- X = #count{T: train(T)}, Y = #sum{NW,T: wagons(T,NW)}.

% wagon(T, I, W) -> Agent W is a wagon within train T at positon I
wagon(T,I,NL+B+I-1) :- wagons(T,NW), I = 1..NW, locomotive(NL),
                        B = #sum{ NW',T' : wagons(T', NW'), T'< T}.

% wagons follow behind their locomotive
:- wagon(T,_,W), path(T,C,P), not path(W,C,P).

% position of the locomotive, continued after its arrival,
% so that the wagons roll into the target behind it
locomotive_pos(T,S,P)     :- wagon(T,1,_), map(T,S,P).
locomotive_pos(T,S+I,E+I) :- wagon(T,I,_), end_of_path(T,E), map(T,S,E).

% rigid coupling: wagon I is always exactly I cells behind its locomotive
:- wagon(T,I,W), locomotive_pos(T,S,P), end_of_path(T,E), 0 <= P-I, P-I <= E, not map(W,S,P-I).
:- wagon(T,I,W), map(W,S,P), P >= 0, not locomotive_pos(T,S,P+I).


