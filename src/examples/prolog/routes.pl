% Original finite route example. Load this file; call main/0 to print the demo.
node(atrium). node(lab). node(cafe).
node(garden). node(exit). node(island).

edge(atrium, lab).
edge(atrium, cafe).
edge(lab, garden).
edge(cafe, garden).
edge(garden, exit).
edge(lab, exit).

route(X, Y, [X,Y]) :- edge(X, Y).
route(X, Y, [X|Rest]) :- edge(X, Z), route(Z, Y, Rest).

route_deep(X, Y, [X|Rest]) :- edge(X, Z), route_deep(Z, Y, Rest).
route_deep(X, Y, [X,Y]) :- edge(X, Y).

reach_bad(X, Y) :- reach_bad(X, Z), edge(Z, Y).
reach_bad(X, Y) :- edge(X, Y).

reach_late(X, Y) :- edge(X, Y).
reach_late(X, Y) :- reach_late(X, Z), edge(Z, Y).

closed(exit).
open_node(X) :- node(X), \+ closed(X).
open_bad(X) :- \+ closed(X), node(X).

first_step(X, Y) :- edge(X, Y), !.

% Bound the whole findall computation, not each returned route separately.
% No partial bag is exposed when the inference budget is exceeded.
bounded_all(Template, Goal, Limit, Status, Answers) :-
    call_with_inference_limit(findall(Template, Goal, Bag), Limit, Result),
    ( Result == inference_limit_exceeded
    -> Status = unknown, Answers = []
    ;  Status = complete, Answers = Bag
    ).

main :-
    findall(P, route(atrium, exit, P), Routes),
    writeq(routes(Routes)), nl,
    findall(P, route_deep(atrium, exit, P), Deep),
    writeq(recursive_clause_first(Deep)), nl,
    findall(X, open_node(X), Open),
    writeq(open_nodes(Open)), nl,
    findall(X, open_bad(X), BadOpen),
    writeq(negation_first(BadOpen)), nl,
    findall([P,Q], (route(atrium, exit, P), route(cafe, exit, Q)), Pairs),
    length(Pairs, Count), writeq(independent_calls(Count)), nl,
    findall([X,Y], (member(X, [atrium,lab]), first_step(X,Y)), First),
    writeq(cut_inside_call(First)), nl,
    ( first_step(atrium,cafe) -> writeln(bound_cut_query(true))
    ; writeln(bound_cut_query(false)) ),
    bounded_all(Y, reach_bad(atrium,Y), 1000, S1, A1),
    writeq(left_recursive(S1,A1)), nl,
    ( once(reach_late(atrium,lab)) -> writeln(base_first_once(true))
    ; writeln(base_first_once(false)) ),
    bounded_all(Y, reach_late(atrium,Y), 1000, S2, A2),
    writeq(base_first_all(S2,A2)), nl,
    bounded_all(P, route(island,exit,P), 1000, S3, A3),
    writeq(island_routes(S3,A3)), nl.
