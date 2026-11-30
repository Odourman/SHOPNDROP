# Game design

Four shelf rows sit between two open corridors. In each aisle, one autonomous shopper patrols a different horizontal route. Merchandise sits above that traffic strip, with a temporary restock delay after collection and a new position at restock. Prices range from $40 to $240. The lowest-priced product begins within a short walk of the checkout so a first cash-out can teach the controls.

A cart holds four goods. The buyer can cash out sooner or travel deeper for higher-value goods and a full-cart time bonus. Each third checkout advances the level, gives a time bonus and occasionally changes the aisle palette. The four shopper speeds are 1/4, 1/2, 3/4 and 1 step per frame across level ranges 1, 2, 3–5 and 6–9. Different starting positions, endpoints and phases sustain different traffic patterns. The game has one floor plan and lasts until the timer runs out.

For a collision and checkout on the same step, the collision is evaluated first. A 45-frame recovery window prevents consecutive hits from holding the player in place. The first 8 frames briefly stop movement. The collision sound, red cart and moving particle accompany the lost contents. Paid purchases and the running session record remain intact.

The paid sum saturates at $999,999. The HUD uses a right-aligned minus sign, significant digits and a trailing dollar sign. The cargo price is a three-digit number on the status line and the bottom meter shows the occupied slots.
