package com.example.Sample;

import org.springframework.stereotype.Component;


@Component("petrol")
public class PetrolE implements Engine{

	@Override
	public void enginename() {
		// TODO Auto-generated method stub
		System.out.print("Petrol engine");
		
	}

}
