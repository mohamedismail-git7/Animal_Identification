% ============================================
% ANIMAL IDENTIFICATION KNOWLEDGE BASE
% ============================================

% ----------- Animal List -----------
animal(lion).
animal(tiger).
animal(dog).
animal(cat).
animal(parrot).
animal(eagle).
animal(shark).
animal(dolphin).
animal(butterfly).
animal(spider).

% ----------- Physical Characteristics -----------
has_fur(lion).
has_fur(tiger).
has_fur(dog).
has_fur(cat).

has_feathers(parrot).
has_feathers(eagle).

has_scales(shark).

has_stripes(tiger).

can_fly(parrot).
can_fly(eagle).
can_fly(butterfly).

has_wings(parrot).
has_wings(eagle).
has_wings(butterfly).

lives_in_water(shark).
lives_in_water(dolphin).

is_mammal(lion).
is_mammal(tiger).
is_mammal(dog).
is_mammal(cat).
is_mammal(dolphin).

% ----------- Carnivores -----------
is_carnivore(lion).
is_carnivore(tiger).
is_carnivore(shark).

% ADDED (important fix)
is_carnivore(dog).
is_carnivore(cat).

is_domesticated(dog).
is_domesticated(cat).

has_four_legs(lion).
has_four_legs(tiger).
has_four_legs(dog).
has_four_legs(cat).

% ----------- NEW UNIQUE TRAITS -----------
can_bark(dog).
can_meow(cat).

% ----------- Animal Sounds -----------
makes_sound(roar, lion).
makes_sound(roar, tiger).
makes_sound(chirp, parrot).
makes_sound(screech, eagle).

% ----------- Size Classifications -----------
is_large(lion).
is_large(tiger).
is_large(shark).
is_large(dolphin).
is_large(eagle).

is_small(cat).
is_small(butterfly).
is_small(spider).

% ============================================
% IDENTIFICATION RULES
% ============================================

identify_animal(tiger) :-
    has_stripes(tiger),
    has_fur(tiger),
    is_large(tiger),
    is_carnivore(tiger).

identify_animal(lion) :-
    has_fur(lion),
    is_large(lion),
    is_carnivore(lion),
    makes_sound(roar, lion),
    \+ has_stripes(lion).

identify_animal(dog) :-
    has_fur(dog),
    is_domesticated(dog),
    can_bark(dog),
    is_carnivore(dog).

identify_animal(cat) :-
    has_fur(cat),
    is_domesticated(cat),
    can_meow(cat),
    is_carnivore(cat).

identify_animal(parrot) :-
    has_feathers(parrot),
    can_fly(parrot),
    makes_sound(chirp, parrot).

identify_animal(eagle) :-
    has_feathers(eagle),
    can_fly(eagle),
    is_large(eagle),
    makes_sound(screech, eagle).

identify_animal(shark) :-
    lives_in_water(shark),
    has_scales(shark),
    is_carnivore(shark).

identify_animal(dolphin) :-
    lives_in_water(dolphin),
    is_mammal(dolphin),
    is_large(dolphin).

identify_animal(butterfly) :-
    can_fly(butterfly),
    has_wings(butterfly),
    \+ has_feathers(butterfly),
    is_small(butterfly).

identify_animal(spider) :-
    is_small(spider),
    \+ has_fur(spider),
    \+ has_feathers(spider),
    \+ can_fly(spider),
    \+ lives_in_water(spider).

% ============================================
% QUESTION HELPER
% ============================================

ask_question(has_fur, Animal, yes) :- has_fur(Animal).
ask_question(has_fur, Animal, no) :- \+ has_fur(Animal).

ask_question(has_stripes, Animal, yes) :- has_stripes(Animal).
ask_question(has_stripes, Animal, no) :- \+ has_stripes(Animal).

ask_question(can_fly, Animal, yes) :- can_fly(Animal).
ask_question(can_fly, Animal, no) :- \+ can_fly(Animal).

ask_question(lives_in_water, Animal, yes) :- lives_in_water(Animal).
ask_question(lives_in_water, Animal, no) :- \+ lives_in_water(Animal).

ask_question(is_large, Animal, yes) :- is_large(Animal).
ask_question(is_large, Animal, no) :- \+ is_large(Animal).

ask_question(is_domesticated, Animal, yes) :- is_domesticated(Animal).
ask_question(is_domesticated, Animal, no) :- \+ is_domesticated(Animal).

ask_question(is_carnivore, Animal, yes) :- is_carnivore(Animal).
ask_question(is_carnivore, Animal, no) :- \+ is_carnivore(Animal).

ask_question(can_bark, Animal, yes) :- can_bark(Animal).
ask_question(can_bark, Animal, no) :- \+ can_bark(Animal).

ask_question(can_meow, Animal, yes) :- can_meow(Animal).
ask_question(can_meow, Animal, no) :- \+ can_meow(Animal).
