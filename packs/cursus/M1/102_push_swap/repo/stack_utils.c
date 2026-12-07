/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   stack_utils.c                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: xalara <zenid77@gmail.com>                 +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/31 03:16:01 by xalara            #+#    #+#             */
/*   Updated: 2026/11/01 13:00:00 by xalara           ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

/*
** Auxiliares de pila que comparten las estrategias: encontrar un valor y
** subirlo a la cima por el camino mas corto. Las posiciones cuentan desde la
** cima (posicion 0).
*/

/*
** Posicion del valor v en la pila (0 = cima), o -1 si no esta. Como las
** pilas tienen rangos, buscar "el 3" es buscar el cuarto menor.
*/
int	stack_pos(t_list *s, int v)
{
	int	i;

	i = 0;
	while (s)
	{
		if (*(int *)s->content == v)
			return (i);
		s = s->next;
		i++;
	}
	return (-1);
}

/*
** Sube a la cima de a el nodo de la posicion pos por el camino mas corto:
** ra pos veces si esta en la mitad de arriba, rra (size - pos) veces si
** esta en la de abajo.
*/
void	rotate_to_top_a(t_ps *ps, int pos)
{
	int	size;

	size = ft_lstsize(ps->a);
	if (pos <= size / 2)
		while (pos-- > 0)
			ra(ps);
	else
		while (pos++ < size)
			rra(ps);
}

/* Lo mismo para b, con rb y rrb. */
void	rotate_to_top_b(t_ps *ps, int pos)
{
	int	size;

	size = ft_lstsize(ps->b);
	if (pos <= size / 2)
		while (pos-- > 0)
			rb(ps);
	else
		while (pos++ < size)
			rrb(ps);
}
