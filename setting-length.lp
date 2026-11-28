% Setting for trains with a length (see encodings/extensions/length.lp).
% Same as setting-sub.lp, plus the length extension.
%
% Pass the length/2 facts as an additional file, e.g.
%   flaspland solve envs/test/test-len.pkl setting-length.lp envs/test/test-len-length.lp -- -c h=38
%   clingo setting-length.lp envs/test/test-len.lp envs/test/test-len-length.lp -c h=38

% environment physics
#include "encodings/aux/aux.lp".

% specific approach
#include "encodings/constant.lp".
#include "encodings/translations/subnodes.lp".
#include "encodings/pathfinding/path2drive/pathfinding-subnodes.lp".
#include "encodings/pathfinding/path2drive/drive-map.lp".
#include "encodings/pathfinding/path2drive/drive-collisions.lp".

% trains with a length
#include "encodings/extensions/length.lp".

#include "encodings/actions/drive-to-actions.lp".
