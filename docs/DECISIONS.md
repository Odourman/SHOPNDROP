# Development decisions

- Use continuous movement and four connected aisles. A separate shopper per aisle gives steady visibility at the console frame rate and produces predictable risk when changing aisles.
- Use Fire for checkout and proximity for pickup. This preserves a clear decision when to bank an incomplete cart.
- Give the full cart a time bonus and reserve the highest prices for the deepest aisle. Keep the 55-second base round and an upper time cap.
- Run collisions before checkout. Retain the session high through in-game reset and Game Over restarts.
- Keep shelf rendering reflected and use asymmetric registers only in the HUD. First tests showed both wrong F6 bank landing and variable-line kernels. Fix bank selection first, then replace variable band preparation with fixed scanline slots and use sufficient VBLANK margin.
- Use native DASM and real Stella and Gopher2600 for testing. The capture controller can observe game state to select its inputs. All footage comes from Stella's output and the TIA audio callback.
